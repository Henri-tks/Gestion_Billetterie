class TicketingService:
    def __init__(self, db):
        self.db = db

    def enregistrer_vente(self, id_acheteur, id_type_billet, id_event, quantite=1):
        """Enregistre une vente en garantissant la capacité disponible.

        Retourne (True, message) ou (False, message)
        """
        check_query = """
            SELECT e.pepole_limit, COALESCE(SUM(v.quantite), 0)
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            WHERE e.id_event = ?
            GROUP BY e.id_event, e.pepole_limit
        """
        res = self.db.fetch_all(check_query, (id_event,))
        if res:
            capa, vendus = res[0]
            if vendus + quantite > capa:
                return False, f"Capacité insuffisante ! Il reste {capa - vendus} places."

        from datetime import datetime
        insert_query = "INSERT INTO vente (id_event, id_acheteur, id_type_billet, quantite, vente_date) VALUES (?, ?, ?, ?, ?)"
        try:
            with self.db.transaction() as conn:
                cursor = conn.cursor()
                cursor.execute(insert_query, (id_event, id_acheteur, id_type_billet, quantite, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            return True, "Vente réussie."
        except Exception as e:
            return False, str(e)

    # --- Requêtes centralisées pour l'UI ---
    def get_dashboard_stats(self):
        q = """
            SELECT COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0),
                   COUNT(v.id_vente),
                   COUNT(DISTINCT v.id_acheteur),
                   COUNT(DISTINCT e.id_event)
            FROM vente v
            JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            JOIN event e ON v.id_event = e.id_event
        """
        res = self.db.fetch_all(q)
        return res[0] if res and res[0][0] is not None else (0, 0, 0, self.db.fetch_all("SELECT COUNT(*) FROM event")[0][0] if self.db.fetch_all("SELECT COUNT(*) FROM event") else 0)

    def get_popular_events(self, limit=5):
        q = """
            SELECT e.id_event, e.event_name, e.event_date, e.event_loc,
                   e.pepole_limit, COALESCE(SUM(v.quantite), 0) as vendus
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            GROUP BY e.id_event
            ORDER BY vendus DESC
            LIMIT ?
        """
        return self.db.fetch_all(q, (limit,))

    def get_recent_activity(self, limit=20):
        q = """
            SELECT v.vente_date, a.acheteur_prenom, a.acheteur_name,
                   e.event_name, tb.type_name, tb.type_price, COALESCE(v.quantite, 1)
            FROM vente v
            JOIN acheteur a ON v.id_acheteur = a.id_acheteur
            JOIN event e ON v.id_event = e.id_event
            JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            ORDER BY v.vente_date DESC
            LIMIT ?
        """
        return self.db.fetch_all(q, (limit,))

    def get_events_with_stats(self):
        q = """
            SELECT e.id_event, e.event_name, e.event_date, e.event_loc,
                   e.pepole_limit, COALESCE(SUM(v.quantite), 0) as vendus,
                   COALESCE(SUM(tb.type_price * v.quantite), 0) as revenue
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            LEFT JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY e.id_event
            ORDER BY e.event_date
        """
        return self.db.fetch_all(q)

    def get_available_events_for_sale(self):
        q = """
            SELECT e.id_event, e.event_name, e.event_date, e.pepole_limit,
                   COALESCE(SUM(v.quantite), 0) as vendus
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            GROUP BY e.id_event
            HAVING vendus < e.pepole_limit
            ORDER BY e.event_date
        """
        return self.db.fetch_all(q)

    def get_buyers_summary(self):
        q = """
            SELECT a.id_acheteur, a.acheteur_name, a.acheteur_prenom, a.acheteur_email,
                   COUNT(v.id_vente) as achats,
                   COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0) as total
            FROM acheteur a
            LEFT JOIN vente v ON a.id_acheteur = v.id_acheteur
            LEFT JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY a.id_acheteur
            ORDER BY achats DESC
        """
        return self.db.fetch_all(q)

    def get_tickets_for_event(self, id_event):
        q = "SELECT id_type_billet, type_name, type_price FROM type_billet WHERE id_event=?"
        return self.db.fetch_all(q, (id_event,))

    def create_event(self, event_name, event_date, event_loc, pepole_limit):
        q = "INSERT INTO event (event_name, event_date, event_loc, pepole_limit) VALUES (?, ?, ?, ?)"
        return self.db.execute_action(q, (event_name, event_date, event_loc, pepole_limit))

    def create_buyer(self, name, prenom, email):
        q = "INSERT INTO acheteur (acheteur_name, acheteur_prenom, acheteur_email) VALUES (?, ?, ?)"
        return self.db.execute_action(q, (name, prenom, email))

    def create_ticket_type(self, id_event, name, price):
        q = "INSERT INTO type_billet (id_event, type_name, type_price) VALUES (?, ?, ?)"
        return self.db.execute_action(q, (id_event, name, price))

    def get_buyers_list(self):
        q = "SELECT id_acheteur, acheteur_prenom, acheteur_name FROM acheteur"
        return self.db.fetch_all(q)

    def get_sales_evolution(self, limit=10):
        q = """
            SELECT strftime('%Y-%m-%d', v.vente_date) as date,
                   COUNT(v.id_vente) as nb_ventes,
                   SUM(tb.type_price * COALESCE(v.quantite, 1)) as ca
            FROM vente v
            JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY strftime('%Y-%m-%d', v.vente_date)
            ORDER BY date ASC
            LIMIT ?
        """
        return self.db.fetch_all(q, (limit,))

    # Methods used by report generator
    def get_overview_stats(self):
        q = """
            SELECT COUNT(DISTINCT e.id_event),
                   COUNT(v.id_vente),
                   COALESCE(SUM(v.quantite), 0),
                   COUNT(DISTINCT v.id_acheteur),
                   COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0)
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            LEFT JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
        """
        res = self.db.fetch_all(q)
        return res[0] if res else (0, 0, 0, 0, 0)

    def get_top_events_by_revenue(self, limit=5):
        q = """
            SELECT e.event_name,
                   COALESCE(SUM(v.quantite), 0) as billets_vendus,
                   COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0) as revenue
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            LEFT JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY e.id_event
            ORDER BY revenue DESC
            LIMIT ?
        """
        return self.db.fetch_all(q, (limit,))

    def get_top_ticket_type(self):
        q = """
            SELECT tb.type_name, COALESCE(SUM(v.quantite), 0) as total
            FROM type_billet tb
            LEFT JOIN vente v ON tb.id_type_billet = v.id_type_billet
            GROUP BY tb.type_name
            ORDER BY total DESC
            LIMIT 1
        """
        res = self.db.fetch_all(q)
        return res[0] if res else (None, 0)

    def get_top_clients(self, limit=5):
        q = """
            SELECT a.acheteur_prenom, a.acheteur_name,
                   COUNT(v.id_vente) as achats,
                   COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0) as total
            FROM acheteur a
            LEFT JOIN vente v ON a.id_acheteur = v.id_acheteur
            LEFT JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY a.id_acheteur
            ORDER BY total DESC
            LIMIT ?
        """
        return self.db.fetch_all(q, (limit,))

    def get_fill_rates(self):
        q = """
            SELECT e.event_name, e.pepole_limit, COALESCE(SUM(v.quantite), 0) as vendus
            FROM event e
            LEFT JOIN vente v ON e.id_event = v.id_event
            GROUP BY e.id_event
            ORDER BY e.event_date
        """
        return self.db.fetch_all(q)

    def get_evolution_by_date(self):
        q = """
            SELECT strftime('%Y-%m-%d', v.vente_date) as date,
                   COUNT(v.id_vente) as nb_transactions,
                   COALESCE(SUM(v.quantite), 0) as nb_billets,
                   COALESCE(SUM(tb.type_price * COALESCE(v.quantite, 1)), 0) as ca
            FROM vente v
            JOIN type_billet tb ON v.id_type_billet = tb.id_type_billet
            GROUP BY strftime('%Y-%m-%d', v.vente_date)
            ORDER BY date ASC
        """
        return self.db.fetch_all(q)