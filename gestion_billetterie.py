import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import Database
from service import TicketingService
import os
from datetime import datetime

class ModernTicketingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("TicketHub - Système de Billetterie")
        self.root.geometry("1680x1000")
        self.root.configure(bg='#0f172a')
        
        # Palette de couleurs moderne
        self.colors = {
            'bg_dark': '#0f172a',      # Fond principal
            'bg_card': '#1e293b',      # Cartes
            'bg_hover': '#334155',     # Hover
            'primary': '#6366f1',      # Indigo
            'primary_light': '#818cf8',
            'success': '#10b981',      # Vert
            'warning': '#f59e0b',      # Orange
            'danger': '#ef4444',       # Rouge
            'text_primary': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'border': '#334155'
        }
        
        # Initialisation de la base de données
        self.db = Database()
        self.service = TicketingService(self.db)
        self._initialiser_base()
        
        # Variables
        self.selected_event_id = None
        
        # Construction de l'interface
        self._create_sidebar()
        self._create_main_area()
        
        # Afficher le dashboard par défaut
        self._show_dashboard()
        
    def _initialiser_base(self):
        """Initialise la base de données avec le schéma"""
        conn = self.db.connect()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='event'")
            if not cursor.fetchone():
                cursor.executescript("""
                    DROP TABLE IF EXISTS vente;
                    DROP TABLE IF EXISTS acheteur;
                    DROP TABLE IF EXISTS type_billet;
                    DROP TABLE IF EXISTS event;

                    CREATE TABLE event(
                        id_event integer primary key autoincrement,
                        event_name varchar(25) not null,
                        event_date datetime not null,
                        event_loc varchar(750) not null,
                        pepole_limit integer
                    );

                    CREATE TABLE type_billet (
                        id_type_billet integer primary key autoincrement,
                        id_event integer not null,
                        type_name varchar(25) not null,
                        type_price float not null,
                        foreign key (id_event) references event(id_event)
                    );

                    CREATE TABLE acheteur (
                        id_acheteur integer primary key autoincrement,
                        acheteur_name varchar(50) not null,
                        acheteur_prenom varchar(50) not null,
                        acheteur_email varchar(100) not null
                    );

                    CREATE TABLE vente (
                        id_vente integer primary key autoincrement,
                        id_event integer not null,
                        id_acheteur integer not null,
                        id_type_billet integer not null,
                        quantite integer default 1,
                        vente_date datetime not null,
                        foreign key (id_event) references event(id_event),
                        foreign key (id_acheteur) references acheteur(id_acheteur),
                        foreign key (id_type_billet) references type_billet(id_type_billet)
                    );
                """)
                conn.commit()
                
                cursor.execute("SELECT COUNT(*) FROM event")
                if cursor.fetchone()[0] == 0:
                    self._peupler_donnees_demo()
        except Exception as e:
            print(f"Erreur initialisation: {e}")
        finally:
            conn.close()
    
    def _peupler_donnees_demo(self):
        """Ajoute des données de démonstration"""
        events_data = [
            ("Festival Rock 2026", "2026-05-20 20:00", "Zénith de Paris", 5000),
            ("Conférence Tech & IA", "2026-06-12 14:00", "Paris Convention Center", 800),
            ("Electro Night", "2026-07-15 22:00", "Bercy Arena", 12000),
            ("Concert Jazz", "2026-08-05 19:30", "Olympia", 2000),
            ("Théâtre Musical", "2026-09-10 20:00", "Théâtre Mogador", 1500)
        ]
        
        for event in events_data:
            self.service.create_event(event[0], event[1], event[2], event[3])
        
        # Types de billets
        ticket_types = [
            (1, "Standard", 45.0), (1, "Premium", 85.0), (1, "VIP", 150.0),
            (2, "Unique", 25.0), (2, "Premium", 50.0),
            (3, "Early Bird", 35.0), (3, "Standard", 50.0), (3, "VIP", 120.0),
            (4, "Standard", 40.0), (4, "VIP", 90.0),
            (5, "Catégorie 1", 65.0), (5, "Catégorie 2", 45.0), (5, "Catégorie 3", 30.0)
        ]
        
        for tt in ticket_types:
            self.service.create_ticket_type(tt[0], tt[1], tt[2])
        
        # Acheteurs
        buyers = [
            ("Dubois", "Alice", "alice.dubois@email.com"),
            ("Martin", "Bob", "bob.martin@email.com"),
            ("Petit", "Claire", "claire.petit@email.com"),
            ("Durand", "David", "david.durand@email.com"),
            ("Bernard", "Emma", "emma.bernard@email.com")
        ]
        
        for buyer in buyers:
            self.service.create_buyer(buyer[0], buyer[1], buyer[2])
        
        # Ventes (acheteur, type_billet, event, quantité)
        # acheteur: 1=Alice, 2=Bob, 3=Claire, 4=David, 5=Emma
        # type_billet: 1-3 pour event 1, 4-5 pour event 2, 6-8 pour event 3, 9-10 pour event 4, 11-13 pour event 5
        sales = [
            (1, 1, 1, 2),   # Alice achète 2 Standard pour Festival Rock
            (2, 2, 1, 1),   # Bob achète 1 Premium pour Festival Rock
            (3, 4, 2, 3),   # Claire achète 3 Unique pour Conférence Tech
            (1, 3, 1, 1),   # Alice achète 1 VIP pour Festival Rock
            (4, 6, 3, 2),   # David achète 2 Early Bird pour Electro Night
            (5, 7, 3, 1),   # Emma achète 1 Standard pour Electro Night
            (2, 9, 4, 1),   # Bob achète 1 Standard pour Concert Jazz
            (3, 11, 5, 2),  # Claire achète 2 Catégorie 1 pour Théâtre
        ]
        
        for sale in sales:
            result, message = self.service.enregistrer_vente(*sale)
            if not result:
                print(f"Erreur vente: {message}")
    
    def _create_sidebar(self):
        """Création de la barre latérale"""
        sidebar = tk.Frame(self.root, bg=self.colors['bg_card'], width=280)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        
        # Logo / Header
        header = tk.Frame(sidebar, bg=self.colors['bg_card'], height=80)
        header.pack(fill='x')
        
        logo_frame = tk.Frame(header, bg=self.colors['primary'])
        logo_frame.place(relx=0.5, rely=0.5, anchor='center', width=50, height=50)
        
        tk.Label(logo_frame, text="TH", font=('Arial', 22, 'bold'),
                bg=self.colors['primary'], fg='white').place(relx=0.5, rely=0.5, anchor='center')
        
        tk.Label(sidebar, text="TicketHub Pro", font=('Arial', 16, 'bold'),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(pady=(5, 20))
        
        # Menu navigation
        self.menu_buttons = {}
        menu_items = [
            ("🏠 Dashboard", "dashboard"),
            ("🎫 Événements", "events"),
            ("🛒 Vendre", "sell"),
            ("👥 Clients", "buyers"),
            ("📊 Rapports", "reports"),
            ("⚙️ Paramètres", "settings")
        ]
        
        for text, key in menu_items:
            btn = tk.Button(sidebar, text=text,
                          font=('Arial', 11),
                          bg=self.colors['bg_card'],
                          fg=self.colors['text_secondary'],
                          activebackground=self.colors['bg_hover'],
                          activeforeground=self.colors['text_primary'],
                          relief='flat', cursor='hand2',
                          anchor='w', padx=30, pady=15,
                          command=lambda k=key: self._menu_click(k))
            btn.pack(fill='x', pady=2)
            self.menu_buttons[key] = btn
        
        # Footer
        footer = tk.Frame(sidebar, bg=self.colors['bg_card'])
        footer.pack(side='bottom', fill='x', pady=20)
        
        tk.Label(footer, text=datetime.now().strftime("%d/%m/%Y %H:%M"),
                font=('Arial', 9), bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack()
        
        tk.Label(footer, text="© 2026 TicketHub",
                font=('Arial', 8), bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(pady=(5, 0))
    
    def _create_main_area(self):
        """Création de la zone principale"""
        self.main_area = tk.Frame(self.root, bg=self.colors['bg_dark'])
        self.main_area.pack(side='right', fill='both', expand=True)
    
    def _menu_click(self, key):
        """Gestion des clics sur le menu"""
        # Réinitialiser tous les boutons
        for btn_key, btn in self.menu_buttons.items():
            if btn_key == key:
                btn.configure(bg=self.colors['primary'], fg='white')
            else:
                btn.configure(bg=self.colors['bg_card'], fg=self.colors['text_secondary'])
        
        # Afficher la section correspondante
        if key == "dashboard":
            self._show_dashboard()
        elif key == "events":
            self._show_events()
        elif key == "sell":
            self._show_sell()
        elif key == "buyers":
            self._show_buyers()
        elif key == "reports":
            self._show_reports()
        elif key == "settings":
            self._show_settings()
    
    def _clear_main_area(self):
        """Nettoie la zone principale"""
        for widget in self.main_area.winfo_children():
            widget.destroy()
    
    def _show_dashboard(self):
        """Affiche le tableau de bord"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        tk.Label(header, text="Tableau de bord",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(header, text="Vue d'ensemble de votre activité",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Statistiques
        stats = self.service.get_dashboard_stats()
        try:
            ca, billets, clients, nb_events = stats
        except Exception:
            ca, billets, clients, nb_events = 0, 0, 0, 0
        
        # Cartes de statistiques
        stats_frame = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        stats_frame.pack(fill='x', padx=40, pady=(0, 30))
        
        stats_data = [
            ("Chiffre d'Affaires", f"{ca:.0f} €", self.colors['success'], "💰"),
            ("Billets Vendus", f"{billets}", self.colors['primary'], "🎫"),
            ("Clients Actifs", f"{clients}", self.colors['warning'], "👥"),
            ("Événements", f"{nb_events}", self.colors['danger'], "🎭")
        ]
        
        for label, value, color, icon in stats_data:
            self._create_stat_card(stats_frame, label, value, color, icon)
        
        # Section graphique et événements
        content = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        content.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        # Événements populaires
        left = tk.Frame(content, bg=self.colors['bg_dark'])
        left.pack(side='left', fill='both', expand=True, padx=(0, 15))
        
        tk.Label(left, text="Événements populaires",
                font=('Arial', 16, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 15))
        
        self._show_popular_events(left)
        
        # Colonne droite - évolution et activité
        right = tk.Frame(content, bg=self.colors['bg_dark'], width=450)
        right.pack(side='right', fill='both')
        right.pack_propagate(False)
        
        # Évolution des ventes
        tk.Label(right, text="Évolution des ventes",
                font=('Arial', 16, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 15))
        
        self._show_sales_evolution(right)
        
        # Activité récente
        tk.Label(right, text="Activité récente",
                font=('Arial', 16, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(20, 15))
        
        self._show_recent_activity(right)
    
    def _create_stat_card(self, parent, label, value, color, icon):
        """Crée une carte de statistique"""
        card = tk.Frame(parent, bg=self.colors['bg_card'],
                       highlightbackground=self.colors['border'],
                       highlightthickness=1)
        card.pack(side='left', fill='both', expand=True, padx=8)
        
        # Barre de couleur
        tk.Frame(card, bg=color, height=4).pack(fill='x')
        
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=25, pady=20)
        
        # Icon et label
        header = tk.Frame(content, bg=self.colors['bg_card'])
        header.pack(fill='x')
        
        tk.Label(header, text=icon, font=('Arial', 24),
                bg=self.colors['bg_card']).pack(side='left')
        
        tk.Label(header, text=label, font=('Arial', 10),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left', padx=(10, 0))
        
        # Valeur
        tk.Label(content, text=value, font=('Arial', 28, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(10, 0))
    
    def _show_popular_events(self, parent):
        """Affiche les événements populaires"""
        events = self.service.get_popular_events()
        for event in events:
            self._create_event_item(parent, event)
    
    def _create_event_item(self, parent, event):
        """Crée un item d'événement compact"""
        id_event, nom, date, lieu, capacite, vendus = event
        taux = (vendus / capacite * 100) if capacite > 0 else 0
        
        card = tk.Frame(parent, bg=self.colors['bg_card'],
                       highlightbackground=self.colors['border'],
                       highlightthickness=1)
        card.pack(fill='x', pady=8)
        
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=20, pady=15)
        
        # Header
        header = tk.Frame(content, bg=self.colors['bg_card'])
        header.pack(fill='x')
        
        tk.Label(header, text=nom, font=('Arial', 13, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        # Badge de taux
        status_color = self.colors['success'] if taux < 75 else self.colors['warning'] if taux < 90 else self.colors['danger']
        badge = tk.Label(header, text=f"{taux:.0f}%", font=('Arial', 10, 'bold'),
                        bg=status_color, fg='white', padx=10, pady=2)
        badge.pack(side='right')
        
        # Info
        info = tk.Frame(content, bg=self.colors['bg_card'])
        info.pack(fill='x', pady=(10, 0))
        
        tk.Label(info, text=f"📅 {date}", font=('Arial', 9),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left', padx=(0, 15))
        
        tk.Label(info, text=f"📍 {lieu}", font=('Arial', 9),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(side='left')
        
        # Jauge
        gauge_bg = tk.Frame(content, bg='#1e293b', height=6)
        gauge_bg.pack(fill='x', pady=(10, 0))
        if taux > 0:
            gauge = tk.Frame(gauge_bg, bg=status_color, height=6)
            gauge.place(relwidth=min(taux/100, 1.0), rely=0)
    
    def _show_recent_activity(self, parent):
        """Affiche l'activité récente"""
        activity_card = tk.Frame(parent, bg=self.colors['bg_card'],
                                highlightbackground=self.colors['border'],
                                highlightthickness=1)
        activity_card.pack(fill='both', expand=True)
        
        canvas = tk.Canvas(activity_card, bg=self.colors['bg_card'], highlightthickness=0)
        scrollbar = tk.Scrollbar(activity_card, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors['bg_card'])
        
        scroll_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Récupérer les ventes récentes
        sales = self.service.get_recent_activity()
        for sale in sales:
            date, prenom, nom, event, ticket_type, price, quantite = sale
            self._create_activity_item(scroll_frame, date, prenom, nom, event, ticket_type, price, quantite)
    
    def _create_activity_item(self, parent, date, prenom, nom, event, ticket_type, price, quantite):
        """Crée un item d'activité"""
        item = tk.Frame(parent, bg=self.colors['bg_card'])
        item.pack(fill='x', padx=20, pady=10)
        
        # Icon
        icon_frame = tk.Frame(item, bg=self.colors['primary'], width=40, height=40)
        icon_frame.pack(side='left')
        icon_frame.pack_propagate(False)
        
        tk.Label(icon_frame, text="✓", font=('Arial', 18, 'bold'),
                bg=self.colors['primary'], fg='white').place(relx=0.5, rely=0.5, anchor='center')
        
        # Info
        info = tk.Frame(item, bg=self.colors['bg_card'])
        info.pack(side='left', fill='x', expand=True, padx=(15, 0))
        
        tk.Label(info, text=f"{prenom} {nom}",
                font=('Arial', 10, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        qte_text = f" (x{quantite})" if quantite > 1 else ""
        tk.Label(info, text=f"{event} - {ticket_type}{qte_text}",
                font=('Arial', 9),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        tk.Label(info, text=date,
                font=('Arial', 8),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        # Prix total
        total = price * quantite
        tk.Label(item, text=f"{total:.0f}€",
                font=('Arial', 11, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['success']).pack(side='right')
        
        # Séparateur
        tk.Frame(parent, bg=self.colors['border'], height=1).pack(fill='x', padx=20)
    
    def _show_events(self):
        """Affiche la gestion des événements"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        left = tk.Frame(header, bg=self.colors['bg_dark'])
        left.pack(side='left', fill='y')
        
        tk.Label(left, text="Gestion des événements",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(left, text="Créer et gérer vos événements",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Bouton ajouter
        btn = tk.Button(header, text="+ Nouvel événement",
                       font=('Arial', 11, 'bold'),
                       bg=self.colors['primary'],
                       fg='white',
                       activebackground=self.colors['primary_light'],
                       relief='flat', cursor='hand2',
                       command=self._add_event,
                       padx=25, pady=12)
        btn.pack(side='right')
        
        # Liste des événements
        events_frame = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        events_frame.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        # Canvas avec scrollbar
        canvas = tk.Canvas(events_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = tk.Scrollbar(events_frame, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scroll_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Récupérer les événements
        events = self.service.get_events_with_stats()
        for event in events:
            self._create_event_card_full(scroll_frame, event)
    
    def _create_event_card_full(self, parent, event):
        """Crée une carte événement complète"""
        id_event, nom, date, lieu, capacite, vendus, revenue = event
        taux = (vendus / capacite * 100) if capacite > 0 else 0
        
        card = tk.Frame(parent, bg=self.colors['bg_card'],
                       highlightbackground=self.colors['border'],
                       highlightthickness=1)
        card.pack(fill='x', pady=10)
        
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Header avec nom et status
        header = tk.Frame(content, bg=self.colors['bg_card'])
        header.pack(fill='x')
        
        tk.Label(header, text=nom, font=('Arial', 18, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        status_color = self.colors['success'] if taux < 75 else self.colors['warning'] if taux < 90 else self.colors['danger']
        status_text = "Disponible" if taux < 90 else "Presque complet" if taux < 100 else "Complet"
        
        status_frame = tk.Frame(header, bg=status_color)
        status_frame.pack(side='right')
        tk.Label(status_frame, text=status_text, font=('Arial', 10, 'bold'),
                bg=status_color, fg='white', padx=15, pady=5).pack()
        
        # Statistiques
        stats = tk.Frame(content, bg=self.colors['bg_card'])
        stats.pack(fill='x', pady=(20, 15))
        
        stat_items = [
            ("📅 Date", date),
            ("📍 Lieu", lieu),
            ("🎫 Billets", f"{vendus}/{capacite}"),
            ("💰 CA", f"{revenue:.0f}€")
        ]
        
        for label, value in stat_items:
            item = tk.Frame(stats, bg=self.colors['bg_card'])
            item.pack(side='left', fill='x', expand=True, padx=10)
            
            tk.Label(item, text=label, font=('Arial', 9),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_secondary']).pack(anchor='w')
            
            tk.Label(item, text=value, font=('Arial', 11, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary']).pack(anchor='w', pady=(2, 0))
        
        # Barre de progression
        gauge_bg = tk.Frame(content, bg='#1e293b', height=8)
        gauge_bg.pack(fill='x', pady=(10, 15))
        if taux > 0:
            gauge = tk.Frame(gauge_bg, bg=status_color, height=8)
            gauge.place(relwidth=min(taux/100, 1.0), rely=0)
        
        tk.Label(content, text=f"Taux de remplissage: {taux:.1f}%",
                font=('Arial', 9),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w')
        
        # Boutons d'action
        actions = tk.Frame(content, bg=self.colors['bg_card'])
        actions.pack(fill='x', pady=(15, 0))
        
        btn_sell = tk.Button(actions, text="Vendre billet",
                            font=('Arial', 10, 'bold'),
                            bg=self.colors['primary'],
                            fg='white',
                            activebackground=self.colors['primary_light'],
                            relief='flat', cursor='hand2',
                            command=lambda: self._show_ticket_dialog(id_event, nom),
                            padx=20, pady=8)
        btn_sell.pack(side='left', padx=(0, 10))
        
        btn_types = tk.Button(actions, text="Types de billets",
                             font=('Arial', 10),
                             bg=self.colors['bg_hover'],
                             fg=self.colors['text_primary'],
                             activebackground=self.colors['border'],
                             relief='flat', cursor='hand2',
                             command=lambda: self._manage_event_ticket_types(id_event, nom),
                             padx=20, pady=8)
        btn_types.pack(side='left')
    
    def _show_sell(self):
        """Affiche l'interface de vente"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        tk.Label(header, text="Vendre un billet",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(header, text="Sélectionnez un événement pour vendre des billets",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Liste des événements pour vente
        content = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        content.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        events = self.service.get_available_events_for_sale()
        
        if not events:
            tk.Label(content, text="Aucun événement disponible pour la vente",
                    font=('Arial', 14),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_secondary']).pack(pady=50)
        else:
            for event in events:
                id_event, nom, date, capacite, vendus = event
                self._create_sell_card(content, id_event, nom, date, capacite, vendus)
    
    def _create_sell_card(self, parent, id_event, nom, date, capacite, vendus):
        """Crée une carte pour la vente"""
        card = tk.Frame(parent, bg=self.colors['bg_card'],
                       highlightbackground=self.colors['border'],
                       highlightthickness=1)
        card.pack(fill='x', pady=10)
        
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Info
        info = tk.Frame(content, bg=self.colors['bg_card'])
        info.pack(side='left', fill='x', expand=True)
        
        tk.Label(info, text=nom, font=('Arial', 16, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(info, text=f"📅 {date}  •  🎫 {capacite - vendus} billets disponibles",
                font=('Arial', 10),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Bouton
        btn = tk.Button(content, text="Vendre →",
                       font=('Arial', 12, 'bold'),
                       bg=self.colors['primary'],
                       fg='white',
                       activebackground=self.colors['primary_light'],
                       relief='flat', cursor='hand2',
                       command=lambda: self._show_ticket_dialog(id_event, nom),
                       padx=30, pady=12)
        btn.pack(side='right')
    
    def _show_buyers(self):
        """Affiche la gestion des clients"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        left = tk.Frame(header, bg=self.colors['bg_dark'])
        left.pack(side='left', fill='y')
        
        tk.Label(left, text="Gestion des clients",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(left, text="Base de données clients",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Bouton ajouter
        btn = tk.Button(header, text="+ Nouveau client",
                       font=('Arial', 11, 'bold'),
                       bg=self.colors['primary'],
                       fg='white',
                       activebackground=self.colors['primary_light'],
                       relief='flat', cursor='hand2',
                       command=self._add_buyer,
                       padx=25, pady=12)
        btn.pack(side='right')
        
        # Liste des clients
        buyers_frame = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        buyers_frame.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        # Canvas avec scrollbar
        canvas = tk.Canvas(buyers_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = tk.Scrollbar(buyers_frame, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scroll_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Récupérer les clients
        buyers = self.service.get_buyers_summary()
        for buyer in buyers:
            self._create_buyer_card(scroll_frame, buyer)
    
    def _create_buyer_card(self, parent, buyer):
        """Crée une carte client"""
        id_acheteur, nom, prenom, email, achats, total = buyer
        
        card = tk.Frame(parent, bg=self.colors['bg_card'],
                       highlightbackground=self.colors['border'],
                       highlightthickness=1)
        card.pack(fill='x', pady=10)
        
        content = tk.Frame(card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=30, pady=20)
        
        # Avatar
        avatar = tk.Frame(content, bg=self.colors['primary'], width=60, height=60)
        avatar.pack(side='left')
        avatar.pack_propagate(False)
        
        initiales = f"{prenom[0]}{nom[0]}".upper()
        tk.Label(avatar, text=initiales, font=('Arial', 20, 'bold'),
                bg=self.colors['primary'], fg='white').place(relx=0.5, rely=0.5, anchor='center')
        
        # Info
        info = tk.Frame(content, bg=self.colors['bg_card'])
        info.pack(side='left', fill='x', expand=True, padx=(20, 0))
        
        tk.Label(info, text=f"{prenom} {nom}",
                font=('Arial', 14, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(info, text=email,
                font=('Arial', 10),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(2, 0))
        
        tk.Label(info, text=f"{achats} achat(s) • Total: {total:.0f}€",
                font=('Arial', 9),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
    
    def _show_reports(self):
        """Affiche les rapports"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        tk.Label(header, text="Rapports et analyses",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(header, text="Statistiques détaillées de votre activité",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Contenu du rapport
        content = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        content.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        # Rapport textuel
        report_card = tk.Frame(content, bg=self.colors['bg_card'],
                              highlightbackground=self.colors['border'],
                              highlightthickness=1)
        report_card.pack(fill='both', expand=True)
        
        text_area = scrolledtext.ScrolledText(report_card,
                                              font=('Consolas', 10),
                                              bg=self.colors['bg_card'],
                                              fg=self.colors['text_primary'],
                                              insertbackground=self.colors['text_primary'],
                                              relief='flat',
                                              padx=20, pady=20)
        text_area.pack(fill='both', expand=True)
        
        # Générer le rapport
        rapport = self._generate_report()
        text_area.insert('1.0', rapport)
        text_area.configure(state='disabled')
    
    def _generate_report(self):
        """Génère le rapport complet"""
        rapport = "=" * 80 + "\n"
        rapport += "                        RAPPORT D'ACTIVITÉ TICKETHUB\n"
        rapport += "=" * 80 + "\n\n"
        
        # 1. Vue d'ensemble
        nb_events, nb_transactions, nb_billets, nb_clients, ca = self.service.get_overview_stats()
        rapport += "📊 VUE D'ENSEMBLE\n"
        rapport += "-" * 80 + "\n"
        rapport += f"   Nombre d'événements :        {nb_events or 0}\n"
        rapport += f"   Transactions :               {nb_transactions or 0}\n"
        rapport += f"   Billets vendus :             {nb_billets or 0}\n"
        rapport += f"   Clients uniques :            {nb_clients or 0}\n"
        rapport += f"   Chiffre d'affaires total :   {ca or 0:.2f} €\n\n"
        
        # 2. Top événements par CA
        rapport += "🎯 TOP 5 ÉVÉNEMENTS PAR CHIFFRE D'AFFAIRES\n"
        rapport += "-" * 80 + "\n"
        top_events = self.service.get_top_events_by_revenue()
        for idx, (nom, vendus, revenue) in enumerate(top_events, 1):
            rapport += f"   {idx}. {nom:<30} {vendus or 0:>4} billets   {revenue or 0:>8.2f} €\n"
        
        rapport += "\n"
        
        # 3. Type de billet le plus vendu
        rapport += "🎫 TYPE DE BILLET LE PLUS VENDU\n"
        rapport += "-" * 80 + "\n"
        top_ticket = self.service.get_top_ticket_type()
        if top_ticket:
            nom, quantite = top_ticket
            rapport += f"   {nom} - {quantite} billets vendus\n"
        rapport += "\n"
        
        # 4. Meilleurs clients
        rapport += "👥 TOP 5 CLIENTS\n"
        rapport += "-" * 80 + "\n"
        top_clients = self.service.get_top_clients()
        for idx, (prenom, nom, achats, total) in enumerate(top_clients, 1):
            rapport += f"   {idx}. {prenom} {nom:<25} {achats or 0:>3} achats   {total or 0:>8.2f} €\n"
        
        rapport += "\n"
        
        # 5. Taux de remplissage
        rapport += "📈 TAUX DE REMPLISSAGE PAR ÉVÉNEMENT\n"
        rapport += "-" * 80 + "\n"
        taux_events = self.service.get_fill_rates()
        for nom, capacite, vendus in taux_events:
            taux = (vendus / capacite * 100) if capacite > 0 else 0
            barre = "█" * int(taux / 5) + "░" * (20 - int(taux / 5))
            rapport += f"   {nom:<30} [{barre}] {taux:>5.1f}%  ({vendus}/{capacite})\n"
        
        rapport += "\n"
        
        # 6. Évolution des ventes dans le temps
        rapport += "📅 ÉVOLUTION DES VENTES DANS LE TEMPS\n"
        rapport += "-" * 80 + "\n"
        evolution = self.service.get_evolution_by_date()
        for date, nb_trans, nb_billets, ca in evolution:
            rapport += f"   {date}  |  {nb_trans:>2} transactions  |  {nb_billets:>3} billets  |  {ca:>8.2f} €\n"
        
        rapport += "\n" + "=" * 80 + "\n"
        
        return rapport
    
    def _show_settings(self):
        """Affiche les paramètres"""
        self._clear_main_area()
        
        # Header
        header = tk.Frame(self.main_area, bg=self.colors['bg_dark'], height=100)
        header.pack(fill='x', padx=40, pady=(30, 20))
        header.pack_propagate(False)
        
        tk.Label(header, text="Paramètres",
                font=('Arial', 28, 'bold'),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w')
        
        tk.Label(header, text="Configuration de l'application",
                font=('Arial', 12),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_secondary']).pack(anchor='w', pady=(5, 0))
        
        # Contenu
        content = tk.Frame(self.main_area, bg=self.colors['bg_dark'])
        content.pack(fill='both', expand=True, padx=40, pady=(0, 30))
        
        # Options
        options = [
            ("Base de données", "billeterie.db", "💾"),
            ("Thème", "Mode sombre", "🎨"),
            ("Langue", "Français", "🌍"),
            ("Version", "1.0.0", "ℹ️")
        ]
        
        for label, value, icon in options:
            card = tk.Frame(content, bg=self.colors['bg_card'],
                           highlightbackground=self.colors['border'],
                           highlightthickness=1)
            card.pack(fill='x', pady=10)
            
            card_content = tk.Frame(card, bg=self.colors['bg_card'])
            card_content.pack(fill='both', expand=True, padx=30, pady=20)
            
            tk.Label(card_content, text=icon, font=('Arial', 24),
                    bg=self.colors['bg_card']).pack(side='left')
            
            info = tk.Frame(card_content, bg=self.colors['bg_card'])
            info.pack(side='left', fill='x', expand=True, padx=(20, 0))
            
            tk.Label(info, text=label, font=('Arial', 12, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary']).pack(anchor='w')
            
            tk.Label(info, text=value, font=('Arial', 10),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_secondary']).pack(anchor='w', pady=(2, 0))
    
    def _add_event(self):
        """Dialogue d'ajout d'événement"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Nouvel événement")
        dialog.geometry("600x500")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=30, pady=(30, 20))
        
        tk.Label(header, text="Créer un événement",
                font=('Arial', 20, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack()
        
        # Formulaire
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        fields = [
            ("Nom de l'événement", "event_name"),
            ("Date (YYYY-MM-DD HH:MM)", "event_date"),
            ("Lieu", "event_loc"),
            ("Capacité maximale", "pepole_limit")
        ]
        
        entries = {}
        for label, key in fields:
            field_frame = tk.Frame(form, bg=self.colors['bg_dark'])
            field_frame.pack(fill='x', pady=10)
            
            tk.Label(field_frame, text=label,
                    font=('Arial', 11),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
            
            entry = tk.Entry(field_frame,
                            font=('Arial', 12),
                            bg=self.colors['bg_card'],
                            fg=self.colors['text_primary'],
                            insertbackground=self.colors['text_primary'],
                            relief='flat',
                            bd=0)
            entry.pack(fill='x', ipady=8, ipadx=10)
            entries[key] = entry
        
        # Boutons
        buttons = tk.Frame(dialog, bg=self.colors['bg_dark'])
        buttons.pack(fill='x', padx=30, pady=(0, 30))
        
        btn_cancel = tk.Button(buttons, text="Annuler",
                              font=('Arial', 11),
                              bg=self.colors['bg_hover'],
                              fg=self.colors['text_primary'],
                              activebackground=self.colors['border'],
                              relief='flat', cursor='hand2',
                              command=dialog.destroy,
                              padx=25, pady=10)
        btn_cancel.pack(side='right', padx=(10, 0))
        
        btn_save = tk.Button(buttons, text="Créer",
                            font=('Arial', 11, 'bold'),
                            bg=self.colors['primary'],
                            fg='white',
                            activebackground=self.colors['primary_light'],
                            relief='flat', cursor='hand2',
                            command=lambda: self._save_event(entries, dialog),
                            padx=25, pady=10)
        btn_save.pack(side='right')
    
    def _save_event(self, entries, dialog):
        """Sauvegarde l'événement"""
        try:
            self.service.create_event(
                entries['event_name'].get(),
                entries['event_date'].get(),
                entries['event_loc'].get(),
                int(entries['pepole_limit'].get())
            )
            messagebox.showinfo("Succès", "Événement créé avec succès!")
            dialog.destroy()
            self._show_events()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    def _add_buyer(self):
        """Dialogue d'ajout de client"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Nouveau client")
        dialog.geometry("600x450")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=30, pady=(30, 20))
        
        tk.Label(header, text="Ajouter un client",
                font=('Arial', 20, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack()
        
        # Formulaire
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        fields = [
            ("Nom", "name"),
            ("Prénom", "prenom"),
            ("Email", "email")
        ]
        
        entries = {}
        for label, key in fields:
            field_frame = tk.Frame(form, bg=self.colors['bg_dark'])
            field_frame.pack(fill='x', pady=10)
            
            tk.Label(field_frame, text=label,
                    font=('Arial', 11),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['text_primary']).pack(anchor='w', pady=(0, 5))
            
            entry = tk.Entry(field_frame,
                            font=('Arial', 12),
                            bg=self.colors['bg_card'],
                            fg=self.colors['text_primary'],
                            insertbackground=self.colors['text_primary'],
                            relief='flat',
                            bd=0)
            entry.pack(fill='x', ipady=8, ipadx=10)
            entries[key] = entry
        
        # Boutons
        buttons = tk.Frame(dialog, bg=self.colors['bg_dark'])
        buttons.pack(fill='x', padx=30, pady=(0, 30))
        
        btn_cancel = tk.Button(buttons, text="Annuler",
                              font=('Arial', 11),
                              bg=self.colors['bg_hover'],
                              fg=self.colors['text_primary'],
                              activebackground=self.colors['border'],
                              relief='flat', cursor='hand2',
                              command=dialog.destroy,
                              padx=25, pady=10)
        btn_cancel.pack(side='right', padx=(10, 0))
        
        btn_save = tk.Button(buttons, text="Ajouter",
                            font=('Arial', 11, 'bold'),
                            bg=self.colors['primary'],
                            fg='white',
                            activebackground=self.colors['primary_light'],
                            relief='flat', cursor='hand2',
                            command=lambda: self._save_buyer(entries, dialog),
                            padx=25, pady=10)
        btn_save.pack(side='right')
    
    def _save_buyer(self, entries, dialog):
        """Sauvegarde le client"""
        try:
            self.service.create_buyer(entries['name'].get(), entries['prenom'].get(), entries['email'].get())
            messagebox.showinfo("Succès", "Client ajouté avec succès!")
            dialog.destroy()
            self._show_buyers()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    def _show_ticket_dialog(self, id_event, event_name):
        """Dialogue de vente de billets"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Vendre - {event_name}")
        dialog.geometry("700x600")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=30, pady=(30, 20))
        
        tk.Label(header, text=f"Vendre un billet",
                font=('Arial', 20, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack()
        
        tk.Label(header, text=event_name,
                font=('Arial', 12),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(pady=(5, 0))
        
        # Formulaire
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        # Client
        tk.Label(form, text="Client",
                font=('Arial', 11),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(10, 5))
        
        buyers = self.service.get_buyers_list()
        buyer_var = tk.StringVar()
        buyer_combo = ttk.Combobox(form, textvariable=buyer_var, state='readonly', font=('Arial', 12))
        buyer_combo['values'] = [f"{b[1]} {b[2]} (ID: {b[0]})" for b in buyers]
        buyer_combo.pack(fill='x', ipady=8)
        
        # Type de billet
        tk.Label(form, text="Type de billet",
                font=('Arial', 11),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(20, 5))
        
        tickets = self.service.get_tickets_for_event(id_event)
        
        if not tickets:
            tk.Label(form, text="Aucun type de billet disponible pour cet événement",
                    font=('Arial', 11),
                    bg=self.colors['bg_dark'],
                    fg=self.colors['danger']).pack(pady=20)
            return
        
        ticket_var = tk.StringVar()
        ticket_combo = ttk.Combobox(form, textvariable=ticket_var, state='readonly', font=('Arial', 12))
        ticket_combo['values'] = [f"{t[1]} - {t[2]:.0f}€ (ID: {t[0]})" for t in tickets]
        ticket_combo.pack(fill='x', ipady=8)
        
        # Quantité
        tk.Label(form, text="Quantité",
                font=('Arial', 11),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(20, 5))
        
        quantity_frame = tk.Frame(form, bg=self.colors['bg_dark'])
        quantity_frame.pack(fill='x')
        
        quantity_var = tk.IntVar(value=1)
        
        btn_minus = tk.Button(quantity_frame, text="-",
                             font=('Arial', 14, 'bold'),
                             bg=self.colors['bg_hover'],
                             fg=self.colors['text_primary'],
                             activebackground=self.colors['border'],
                             relief='flat', cursor='hand2',
                             command=lambda: self._change_quantity(quantity_var, quantity_label, -1),
                             width=3, height=1)
        btn_minus.pack(side='left', padx=(0, 10))
        
        quantity_label = tk.Label(quantity_frame, text="1",
                                 font=('Arial', 18, 'bold'),
                                 bg=self.colors['bg_card'],
                                 fg=self.colors['text_primary'],
                                 width=5)
        quantity_label.pack(side='left', padx=10)
        
        btn_plus = tk.Button(quantity_frame, text="+",
                            font=('Arial', 14, 'bold'),
                            bg=self.colors['bg_hover'],
                            fg=self.colors['text_primary'],
                            activebackground=self.colors['border'],
                            relief='flat', cursor='hand2',
                            command=lambda: self._change_quantity(quantity_var, quantity_label, 1),
                            width=3, height=1)
        btn_plus.pack(side='left', padx=(10, 0))
        
        # Boutons
        buttons = tk.Frame(dialog, bg=self.colors['bg_dark'])
        buttons.pack(fill='x', padx=30, pady=(0, 30))
        
        btn_cancel = tk.Button(buttons, text="Annuler",
                              font=('Arial', 11),
                              bg=self.colors['bg_hover'],
                              fg=self.colors['text_primary'],
                              activebackground=self.colors['border'],
                              relief='flat', cursor='hand2',
                              command=dialog.destroy,
                              padx=25, pady=10)
        btn_cancel.pack(side='right', padx=(10, 0))
        
        btn_sell = tk.Button(buttons, text="Confirmer la vente",
                            font=('Arial', 11, 'bold'),
                            bg=self.colors['success'],
                            fg='white',
                            activebackground='#059669',
                            relief='flat', cursor='hand2',
                            command=lambda: self._process_sale(id_event, buyer_var, ticket_var, quantity_var, dialog),
                            padx=25, pady=10)
        btn_sell.pack(side='right')
    
    def _process_sale(self, id_event, buyer_var, ticket_var, quantity_var, dialog):
        """Traite la vente"""
        try:
            buyer_text = buyer_var.get()
            ticket_text = ticket_var.get()
            quantity = quantity_var.get()
            
            if not buyer_text or not ticket_text:
                messagebox.showerror("Erreur", "Veuillez sélectionner un client et un type de billet")
                return
            
            if quantity < 1:
                messagebox.showerror("Erreur", "La quantité doit être au moins 1")
                return
            
            # Extraire les IDs
            id_acheteur = int(buyer_text.split("ID: ")[1].rstrip(")"))
            id_type_billet = int(ticket_text.split("ID: ")[1].rstrip(")"))
            
            # service.enregistrer_vente signature: (id_acheteur, id_type_billet, id_event, quantite)
            result, msg = self.service.enregistrer_vente(id_acheteur, id_type_billet, id_event, quantity)
            if not result:
                messagebox.showerror("Erreur", msg)
                return
            
            messagebox.showinfo("Succès", f"{quantity} billet(s) enregistré(s) avec succès!")
            dialog.destroy()
            self._show_dashboard()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    def _manage_event_ticket_types(self, id_event, event_name):
        """Gère les types de billets d'un événement"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Types de billets - {event_name}")
        dialog.geometry("700x550")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=30, pady=(30, 20))
        
        tk.Label(header, text="Types de billets",
                font=('Arial', 20, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack()
        
        tk.Label(header, text=event_name,
                font=('Arial', 12),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary']).pack(pady=(5, 0))
        
        # Liste
        content = tk.Frame(dialog, bg=self.colors['bg_dark'])
        content.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        tickets = self.service.get_tickets_for_event(id_event)
        
        for ticket in tickets:
            id_type, nom, prix = ticket
            item = tk.Frame(content, bg=self.colors['bg_card'],
                           highlightbackground=self.colors['border'],
                           highlightthickness=1)
            item.pack(fill='x', pady=5)
            
            item_content = tk.Frame(item, bg=self.colors['bg_card'])
            item_content.pack(fill='x', padx=20, pady=15)
            
            tk.Label(item_content, text=nom,
                    font=('Arial', 13, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_primary']).pack(side='left')
            
            tk.Label(item_content, text=f"{prix:.0f}€",
                    font=('Arial', 13, 'bold'),
                    bg=self.colors['bg_card'],
                    fg=self.colors['success']).pack(side='right')
        
        # Bouton ajouter
        btn = tk.Button(dialog, text="+ Ajouter un type",
                       font=('Arial', 11, 'bold'),
                       bg=self.colors['primary'],
                       fg='white',
                       activebackground=self.colors['primary_light'],
                       relief='flat', cursor='hand2',
                       command=lambda: self._add_ticket_type(id_event, event_name, dialog),
                       padx=25, pady=10)
        btn.pack(pady=(0, 30))
    
    def _add_ticket_type(self, id_event, event_name, parent_dialog):
        """Ajoute un type de billet"""
        dialog = tk.Toplevel(parent_dialog)
        dialog.title("Nouveau type de billet")
        dialog.geometry("500x350")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(parent_dialog)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['bg_card'])
        header.pack(fill='x', padx=30, pady=(30, 20))
        
        tk.Label(header, text="Nouveau type de billet",
                font=('Arial', 18, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack()
        
        # Formulaire
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill='both', expand=True, padx=30, pady=(0, 20))
        
        # Nom
        tk.Label(form, text="Nom du type",
                font=('Arial', 11),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(10, 5))
        
        name_entry = tk.Entry(form, font=('Arial', 12),
                             bg=self.colors['bg_card'],
                             fg=self.colors['text_primary'],
                             insertbackground=self.colors['text_primary'],
                             relief='flat', bd=0)
        name_entry.pack(fill='x', ipady=8, ipadx=10)
        
        # Prix
        tk.Label(form, text="Prix (€)",
                font=('Arial', 11),
                bg=self.colors['bg_dark'],
                fg=self.colors['text_primary']).pack(anchor='w', pady=(20, 5))
        
        price_entry = tk.Entry(form, font=('Arial', 12),
                              bg=self.colors['bg_card'],
                              fg=self.colors['text_primary'],
                              insertbackground=self.colors['text_primary'],
                              relief='flat', bd=0)
        price_entry.pack(fill='x', ipady=8, ipadx=10)
        
        # Boutons
        buttons = tk.Frame(dialog, bg=self.colors['bg_dark'])
        buttons.pack(fill='x', padx=30, pady=(0, 30))
        
        btn_cancel = tk.Button(buttons, text="Annuler",
                              font=('Arial', 11),
                              bg=self.colors['bg_hover'],
                              fg=self.colors['text_primary'],
                              activebackground=self.colors['border'],
                              relief='flat', cursor='hand2',
                              command=dialog.destroy,
                              padx=25, pady=10)
        btn_cancel.pack(side='right', padx=(10, 0))
        
        btn_save = tk.Button(buttons, text="Ajouter",
                            font=('Arial', 11, 'bold'),
                            bg=self.colors['primary'],
                            fg='white',
                            activebackground=self.colors['primary_light'],
                            relief='flat', cursor='hand2',
                            command=lambda: self._save_ticket_type(id_event, name_entry, price_entry, dialog, parent_dialog),
                            padx=25, pady=10)
        btn_save.pack(side='right')
    
    def _save_ticket_type(self, id_event, name_entry, price_entry, dialog, parent_dialog):
        """Sauvegarde le type de billet"""
        try:
            self.service.create_ticket_type(id_event, name_entry.get(), float(price_entry.get()))
            messagebox.showinfo("Succès", "Type de billet ajouté!")
            dialog.destroy()
            parent_dialog.destroy()
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    def _manage_ticket_types(self):
        """Gère tous les types de billets"""
        messagebox.showinfo("Info", "Utilisez la section Événements pour gérer les types de billets")
    
    def _refresh_all(self):
        """Rafraîchit toutes les données"""
        self._show_dashboard()
        messagebox.showinfo("Succès", "Données rafraîchies!")
    
    def _change_quantity(self, var, label, delta):
        """Change la quantité de billets"""
        current = var.get()
        new_value = max(1, current + delta)
        var.set(new_value)
        label.configure(text=str(new_value))
    
    def _show_sales_evolution(self, parent):
        """Affiche l'évolution des ventes dans le temps"""
        evolution_card = tk.Frame(parent, bg=self.colors['bg_card'],
                                 highlightbackground=self.colors['border'],
                                 highlightthickness=1)
        evolution_card.pack(fill='x', pady=(0, 20))
        
        content = tk.Frame(evolution_card, bg=self.colors['bg_card'])
        content.pack(fill='both', expand=True, padx=20, pady=15)
        
        # Récupérer l'évolution des ventes
        evolution = self.service.get_sales_evolution()
        
        if not evolution:
            tk.Label(content, text="Aucune vente pour le moment",
                    font=('Arial', 10),
                    bg=self.colors['bg_card'],
                    fg=self.colors['text_secondary']).pack(pady=20)
            return
        
        # Trouver la valeur max pour l'échelle
        max_ca = max(row[2] for row in evolution) if evolution else 1
        
        # Afficher chaque jour
        for date, nb_ventes, ca in evolution:
            day_frame = tk.Frame(content, bg=self.colors['bg_card'])
            day_frame.pack(fill='x', pady=5)
            
            # Date
            date_label = tk.Label(day_frame, text=date[-5:],  # MM-DD
                                 font=('Arial', 8),
                                 bg=self.colors['bg_card'],
                                 fg=self.colors['text_secondary'],
                                 width=8)
            date_label.pack(side='left')
            
            # Barre de progression
            bar_width = int((ca / max_ca) * 200) if max_ca > 0 else 0
            bar_container = tk.Frame(day_frame, bg=self.colors['bg_dark'], height=20, width=200)
            bar_container.pack(side='left', padx=(5, 10))
            bar_container.pack_propagate(False)
            
            if bar_width > 0:
                bar = tk.Frame(bar_container, bg=self.colors['primary'], height=20)
                bar.place(x=0, y=0, width=bar_width)
            
            # CA
            ca_label = tk.Label(day_frame, text=f"{ca:.0f}€",
                               font=('Arial', 9, 'bold'),
                               bg=self.colors['bg_card'],
                               fg=self.colors['text_primary'])
            ca_label.pack(side='left')
        
        # Total
        total_frame = tk.Frame(content, bg=self.colors['border'], height=1)
        total_frame.pack(fill='x', pady=(10, 10))
        
        total_ventes = sum(row[1] for row in evolution)
        total_ca = sum(row[2] for row in evolution)
        
        summary = tk.Frame(content, bg=self.colors['bg_card'])
        summary.pack(fill='x')
        
        tk.Label(summary, text="Total:",
                font=('Arial', 10, 'bold'),
                bg=self.colors['bg_card'],
                fg=self.colors['text_primary']).pack(side='left')
        
        tk.Label(summary, text=f"{total_ventes} ventes • {total_ca:.0f}€",
                font=('Arial', 10),
                bg=self.colors['bg_card'],
                fg=self.colors['success']).pack(side='left', padx=(10, 0))

def main():
    root = tk.Tk()
    app = ModernTicketingGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
