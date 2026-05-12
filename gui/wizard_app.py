import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
import os

from tools.utils import natural_sort_key, sanitize_filename, MODULES_OK
from tools.parser import TBCParser, parse_observation_text
from tools.pdf_generator import ANCFCC_PDF, FICHE_SIGNALETIQUE_PDF, OBSERVATIONS_PDF

# ==========================================
# 4. الواجهة الرئيسية بالنظام الذكي
# ==========================================
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class GpsTBCWizardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GpsTBC - Système Professionnel ANCFCC (V-Max)")
        self.geometry("1000x750")
        
        self.data_store = {
            'sd': '', 'prop': '', 'nat': 'Lotissement', 'req': '', 'titre': '', 'cadastre': "d'Oujda",
            'determinations': {}, 'unique_pts': [], 'config': {}, 'observations': ''
        }
        self.html_vars = {
            "1ere Détermination": ctk.StringVar(),
            "2eme Détermination": ctk.StringVar(),
            "Coord. définitives": ctk.StringVar()
        }
        self.img_folder = ""
        self.image_files = []
        self.image_to_point = {}
        self.current_img_idx = 0
        
        self.current_step = 1
        self.setup_ui()
        self.show_step(1)

        if not MODULES_OK:
            messagebox.showwarning("Avertissement", "Les bibliothèques 'Pillow', 'pyproj' ou 'requests' ne sont pas installées.\nLes images Google Maps ne fonctionneront pas.\nTapez dans le terminal: pip install Pillow pyproj requests")

    def setup_ui(self):
        self.header_frame = ctk.CTkFrame(self, height=60, fg_color="#17a2b8")
        self.header_frame.pack(fill="x")
        self.lbl_header = ctk.CTkLabel(self.header_frame, text="", font=("Arial", 20, "bold"), text_color="white")
        self.lbl_header.pack(pady=15)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=20)

        self.footer_frame = ctk.CTkFrame(self, height=60, fg_color="transparent")
        self.footer_frame.pack(fill="x", side="bottom", pady=15, padx=20)
        
        self.btn_prev = ctk.CTkButton(self.footer_frame, text="< Précédent", command=self.prev_step, width=120)
        self.btn_next = ctk.CTkButton(self.footer_frame, text="Suivant >", command=self.next_step, width=120)
        self.btn_finish = ctk.CTkButton(self.footer_frame, text="Générer le Dossier Complet", fg_color="#28a745", hover_color="#218838", command=self.finish_wizard, width=200, font=("Arial", 14, "bold"))
        
        self.frames = {
            1: self.create_step_1_infos(),
            2: self.create_step_2_html(),
            3: self.create_step_3_ref_silh(),
            4: self.create_step_4_images_gallery(),
            5: self.create_step_5_observations()
        }

    def create_step_1_infos(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        grid_frame = ctk.CTkFrame(frame)
        grid_frame.pack(pady=20, padx=50, fill="both", expand=True)

        ctk.CTkLabel(grid_frame, text="Numéro de SD :", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=20, pady=15, sticky="e")
        self.inp_sd = ctk.CTkEntry(grid_frame, width=300)
        self.inp_sd.grid(row=0, column=1, padx=20, pady=15, sticky="w")

        ctk.CTkLabel(grid_frame, text="Propriété dite :", font=("Arial", 14, "bold")).grid(row=1, column=0, padx=20, pady=15, sticky="e")
        self.inp_prop = ctk.CTkEntry(grid_frame, width=300)
        self.inp_prop.grid(row=1, column=1, padx=20, pady=15, sticky="w")

        ctk.CTkLabel(grid_frame, text="Nature de l'affaire :", font=("Arial", 14, "bold")).grid(row=2, column=0, padx=20, pady=15, sticky="e")
        self.inp_nat = ctk.CTkEntry(grid_frame, width=300)
        self.inp_nat.insert(0, "Lotissement")
        self.inp_nat.grid(row=2, column=1, padx=20, pady=15, sticky="w")

        ctk.CTkLabel(grid_frame, text="Réquisition N° :", font=("Arial", 14, "bold")).grid(row=3, column=0, padx=20, pady=15, sticky="e")
        self.inp_req = ctk.CTkEntry(grid_frame, width=300)
        self.inp_req.grid(row=3, column=1, padx=20, pady=15, sticky="w")

        ctk.CTkLabel(grid_frame, text="Titre :", font=("Arial", 14, "bold")).grid(row=4, column=0, padx=20, pady=15, sticky="e")
        self.inp_titre = ctk.CTkEntry(grid_frame, width=300)
        self.inp_titre.grid(row=4, column=1, padx=20, pady=15, sticky="w")

        ctk.CTkLabel(grid_frame, text="Service du Cadastre :", font=("Arial", 14, "bold")).grid(row=5, column=0, padx=20, pady=15, sticky="e")
        self.inp_cadastre = ctk.CTkEntry(grid_frame, width=300)
        self.inp_cadastre.insert(0, "d'Oujda")
        self.inp_cadastre.grid(row=5, column=1, padx=20, pady=15, sticky="w")

        return frame

    def create_step_2_html(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        ctk.CTkLabel(frame, text="Spécifiez le(s) fichier(s) HTML pour les Déterminations de votre dossier :", font=("Arial", 14, "bold")).pack(pady=(10, 20))
        
        for det_type in self.html_vars.keys():
            row = ctk.CTkFrame(frame, fg_color="transparent")
            row.pack(fill="x", pady=10, padx=50)
            ctk.CTkLabel(row, text=det_type + " :", width=200, anchor="e", font=("Arial", 13, "bold")).pack(side="left", padx=10)
            btn = ctk.CTkButton(row, text="Parcourir HTML...", width=120, command=lambda d=det_type: self.browse_html(d))
            btn.pack(side="left", padx=10)
            lbl_file = ctk.CTkLabel(row, textvariable=self.html_vars[det_type], text_color="#17a2b8")
            lbl_file.pack(side="left", padx=10)

        self.lbl_points_count = ctk.CTkLabel(frame, text="📌 Fiches Signalétiques seront générées UNIQUEMENT pour les Coord. définitives.", font=("Arial", 12, "italic"), text_color="#dc3545")
        self.lbl_points_count.pack(pady=30)
        return frame

    def browse_html(self, det_type):
        filepath = filedialog.askopenfilename(filetypes=[("HTML files", "*.html")])
        if filepath: self.html_vars[det_type].set(filepath)

    def create_step_3_ref_silh(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        global_frame = ctk.CTkFrame(frame, fg_color="#e9ecef", corner_radius=5)
        global_frame.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(global_frame, text="Référence Globale :", font=("Arial", 12, "bold"), text_color="black").pack(side="left", padx=10, pady=10)
        self.global_ref_entry = ctk.CTkEntry(global_frame, width=200)
        self.global_ref_entry.pack(side="left", padx=10, pady=10)
        btn_apply_all = ctk.CTkButton(global_frame, text="Appliquer à tous", fg_color="#17a2b8", hover_color="#138496", command=self.apply_global_ref)
        btn_apply_all.pack(side="left", padx=10, pady=10)

        self.ref_silh_scroll = ctk.CTkScrollableFrame(frame)
        self.ref_silh_scroll.pack(fill="both", expand=True)
        self.ref_entries = {}
        self.silh_combos = {}
        return frame

    def build_step_3_dynamic(self):
        for widget in self.ref_silh_scroll.winfo_children(): widget.destroy()
        sd_val = self.data_store['sd']
        default_ref = f"SD{sd_val}GPS" if sd_val else "SD GPS"
        self.global_ref_entry.delete(0, 'end')
        self.global_ref_entry.insert(0, default_ref)

        hdr = ctk.CTkFrame(self.ref_silh_scroll, fg_color="transparent")
        hdr.pack(fill="x", pady=5)
        ctk.CTkLabel(hdr, text="Point", width=100, font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(hdr, text="Référence", width=250, font=("Arial", 12, "bold")).pack(side="left", padx=5)
        ctk.CTkLabel(hdr, text="Silhouette (Texte)", width=250, font=("Arial", 12, "bold")).pack(side="left", padx=5)
        
        opts = ["", "BORN GPS", "P.F", "CROIX GRAVE", "Borne", "BB", "CF"]
        self.ref_entries.clear()
        self.silh_combos.clear()
        self.data_store['config'] = {pt: {'ref': default_ref, 'silh': '', 'img': ''} for pt in self.data_store['unique_pts']}
        
        for pt in self.data_store['unique_pts']:
            row = ctk.CTkFrame(self.ref_silh_scroll)
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=pt, width=100).pack(side="left", padx=5)
            ent = ctk.CTkEntry(row, width=250)
            ent.insert(0, self.data_store['config'][pt]['ref'])
            ent.pack(side="left", padx=5)
            self.ref_entries[pt] = ent
            cmb = ctk.CTkComboBox(row, values=opts, width=250)
            cmb.pack(side="left", padx=5)
            self.silh_combos[pt] = cmb

    def apply_global_ref(self):
        global_val = self.global_ref_entry.get()
        for ent in self.ref_entries.values():
            ent.delete(0, 'end')
            ent.insert(0, global_val)

    def create_step_4_images_gallery(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.pack(fill="x", pady=5)
        btn_folder = ctk.CTkButton(top, text="Ouvrir le dossier des Images 📸", command=self.load_gallery_folder)
        btn_folder.pack(side="left", padx=10)
        self.lbl_folder = ctk.CTkLabel(top, text="Aucun dossier sélectionné")
        self.lbl_folder.pack(side="left", padx=10)
        
        self.gallery_frame = ctk.CTkFrame(frame)
        self.gallery_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.lbl_img_name = ctk.CTkLabel(self.gallery_frame, text="", font=("Arial", 16, "bold"), text_color="#17a2b8")
        self.lbl_img_name.pack(pady=(10, 0))
        
        self.lbl_preview = ctk.CTkLabel(self.gallery_frame, text="Veuillez sélectionner un dossier d'images.", width=650, height=380, fg_color="#e9ecef", corner_radius=10)
        self.lbl_preview.pack(pady=15, padx=10, expand=True)

        controls_frame = ctk.CTkFrame(self.gallery_frame, fg_color="transparent")
        controls_frame.pack(fill="x", pady=10)
        self.btn_prev_img = ctk.CTkButton(controls_frame, text="< Précédent", width=120, command=self.prev_image, state="disabled")
        self.btn_prev_img.pack(side="left", padx=20)
        
        assign_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        assign_frame.pack(side="left", expand=True)
        ctk.CTkLabel(assign_frame, text="Cette image appartient au Point :", font=("Arial", 14, "bold")).pack(side="left", padx=10)
        self.cmb_point_assign = ctk.CTkComboBox(assign_frame, values=[""], width=200, command=self.assign_point_to_image)
        self.cmb_point_assign.pack(side="left", padx=10)
        
        self.btn_next_img = ctk.CTkButton(controls_frame, text="Suivant >", width=120, command=self.next_image, state="disabled")
        self.btn_next_img.pack(side="right", padx=20)
        return frame

    def create_step_5_observations(self):
        frame = ctk.CTkFrame(self.container, fg_color="transparent")
        
        # Title and instructions
        title_frame = ctk.CTkFrame(frame, fg_color="transparent")
        title_frame.pack(fill="x", pady=(10, 20))
        ctk.CTkLabel(title_frame, text="ÉTAPE 5: RAPPORT D'OBSERVATIONS GPS", font=("Arial", 16, "bold"), text_color="#17a2b8").pack()
        ctk.CTkLabel(title_frame, text="Collez les données brutes de Trimble Business Center (TBC) ci-dessous :", font=("Arial", 12), text_color="#6c757d").pack(pady=(5, 10))
        
        # Text area for observations
        text_frame = ctk.CTkFrame(frame, fg_color="transparent")
        text_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(text_frame, text="Données TBC brutes :", font=("Arial", 12, "bold")).pack(anchor="w")
        self.obs_textbox = ctk.CTkTextbox(text_frame, width=800, height=200, font=("Courier", 12))
        self.obs_textbox.pack(fill="both", expand=True, pady=(5, 10))
        
        # Buttons frame
        buttons_frame = ctk.CTkFrame(frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=10)
        
        btn_parse = ctk.CTkButton(buttons_frame, text="Analyser les données", fg_color="#007bff", hover_color="#0056b3", command=self.parse_observations_data, width=150)
        btn_parse.pack(side="left", padx=10)
        
        btn_clear = ctk.CTkButton(buttons_frame, text="Effacer", fg_color="#dc3545", hover_color="#c82333", command=lambda: self.obs_textbox.delete("1.0", "end"), width=100)
        btn_clear.pack(side="left", padx=10)
        
        btn_paste = ctk.CTkButton(buttons_frame, text="Coller", fg_color="#28a745", hover_color="#218838", command=self.paste_observations, width=100)
        btn_paste.pack(side="left", padx=10)
        
        # Status label
        self.obs_status_label = ctk.CTkLabel(frame, text="📋 Prêt à recevoir les données TBC...", font=("Arial", 11), text_color="#6c757d")
        self.obs_status_label.pack(pady=10)
        
        return frame

    def paste_observations(self):
        try:
            self.obs_textbox.event_generate("<<Paste>>")
        except:
            pass

    def parse_observations_data(self):
        raw_text = self.obs_textbox.get("1.0", "end-1c")
        if not raw_text.strip():
            messagebox.showwarning("Avertissement", "Veuillez coller des données TBC avant d'analyser.")
            return
        
        try:
            parsed_data = parse_observation_text(raw_text)
            if parsed_data:
                self.data_store['observations'] = parsed_data
                self.obs_status_label.configure(text=f"✅ {len(parsed_data)} observation(s) analysée(s) avec succès", text_color="#28a745")
                messagebox.showinfo("Succès", f"{len(parsed_data)} observation(s) ont été analysée(s) avec succès.\nLe rapport sera généré avec le dossier complet.")
            else:
                self.obs_status_label.configure(text="❌ Aucune observation valide trouvée", text_color="#dc3545")
                messagebox.showwarning("Avertissement", "Aucune observation valide n'a été trouvée dans les données fournies.")
        except Exception as e:
            self.obs_status_label.configure(text=f"❌ Erreur d'analyse: {str(e)}", text_color="#dc3545")
            messagebox.showerror("Erreur", f"Une erreur est survenue lors de l'analyse :\n{str(e)}")

    def load_gallery_folder(self):
        folder = filedialog.askdirectory()
        if not folder: return
        self.img_folder = folder
        self.lbl_folder.configure(text=os.path.basename(folder))
        valid_exts = ('.png', '.jpg', '.jpeg')
        self.image_files = sorted([f for f in os.listdir(folder) if f.lower().endswith(valid_exts)], key=natural_sort_key)
        if not self.image_files:
            messagebox.showwarning("Vide", "Aucune image trouvée dans ce dossier.")
            return
        
        self.image_to_point = {img: "" for img in self.image_files}
        assigned_pts = set()
        
        for img in self.image_files:
            img_base = os.path.splitext(img)[0].upper()
            for pt in self.data_store['unique_pts']:
                if pt.upper() == img_base and pt not in assigned_pts:
                    self.image_to_point[img] = pt
                    assigned_pts.add(pt)
                    break
                    
        self.current_img_idx = 0
        self.show_current_image()

    # ---------------------------------------------
    # الفلتر الديناميكي للقائمة (Combobox)
    # ---------------------------------------------
    def update_combobox_options(self):
        if not self.image_files: return
        
        current_img = self.image_files[self.current_img_idx]
        current_pt = self.image_to_point.get(current_img, "")
        
        assigned_pts = set(val for val in self.image_to_point.values() if val != "")
        
        options = [""]
        for pt in self.data_store['unique_pts']:
            # كيبان فالقائمة يلا كان ممستعملش، ولا يلا كان هو النقطة ديال هاد التصويرة النيت
            if pt not in assigned_pts or pt == current_pt:
                options.append(pt)
                
        self.cmb_point_assign.configure(values=options)
        self.cmb_point_assign.set(current_pt)

    def show_current_image(self):
        if not self.image_files: return
        img_name = self.image_files[self.current_img_idx]
        img_path = os.path.join(self.img_folder, img_name)
        self.lbl_img_name.configure(text=f"Image {self.current_img_idx + 1} / {len(self.image_files)}  -  [{img_name}]")
        
        try:
            from PIL import Image
            img = Image.open(img_path)
            img.thumbnail((650, 380))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.lbl_preview.configure(image=ctk_img, text="")
        except:
            self.lbl_preview.configure(image="", text="Erreur d'affichage")

        self.update_combobox_options() # هنا كنعيطو للفلتر
        self.btn_prev_img.configure(state="normal" if self.current_img_idx > 0 else "disabled")
        self.btn_next_img.configure(state="normal" if self.current_img_idx < len(self.image_files) - 1 else "disabled")

    def assign_point_to_image(self, selected_val):
        if not self.image_files: return
        img_name = self.image_files[self.current_img_idx]
        self.image_to_point[img_name] = selected_val
        self.update_combobox_options() # فاش كتختار، كيتحدث الفلتر باش يطيرها من القائمة

    def prev_image(self):
        if self.current_img_idx > 0:
            self.current_img_idx -= 1
            self.show_current_image()

    def next_image(self):
        if self.current_img_idx < len(self.image_files) - 1:
            self.current_img_idx += 1
            self.show_current_image()

    def show_step(self, step):
        if step == 2 and self.current_step == 1:
            self.data_store['sd'] = self.inp_sd.get()
            self.data_store['prop'] = self.inp_prop.get()
            self.data_store['nat'] = self.inp_nat.get()
            self.data_store['req'] = self.inp_req.get()
            self.data_store['titre'] = self.inp_titre.get()
            self.data_store['cadastre'] = self.inp_cadastre.get().strip()

        if step == 3 and self.current_step == 2:
            self.data_store['determinations'] = {}
            unique_pts_set = set()
            for det_type, path_var in self.html_vars.items():
                filepath = path_var.get()
                if filepath and os.path.exists(filepath):
                    data, _ = TBCParser.extract_coordinates(filepath)
                    if data:
                        self.data_store['determinations'][det_type] = data
                        for row in data:
                            if row[0].strip(): unique_pts_set.add(row[0].strip())
                            if row[1].strip(): unique_pts_set.add(row[1].strip())
            
            if not self.data_store['determinations']:
                messagebox.showerror("Erreur", "Veuillez charger au moins un fichier HTML pour continuer.")
                return
            self.data_store['unique_pts'] = sorted(list(unique_pts_set))
            self.build_step_3_dynamic()

        if step == 4 and self.current_step == 3:
            for pt in self.data_store['unique_pts']:
                self.data_store['config'][pt]['ref'] = self.ref_entries[pt].get()
                self.data_store['config'][pt]['silh'] = self.silh_combos[pt].get()

        for f in self.frames.values(): f.pack_forget()
        self.frames[step].pack(fill="both", expand=True)
        self.current_step = step

        titles = {
            1: "ÉTAPE 1 : Informations Générales du Dossier",
            2: "ÉTAPE 2 : Importation des Fichiers HTML (TBC)",
            3: "ÉTAPE 3 : Configuration des Références et Silhouettes",
            4: "ÉTAPE 4 : Galerie des Images (FICHES SIGNALETIQUES)",
            5: "ÉTAPE 5 : RAPPORT D'OBSERVATIONS GPS"
        }
        self.lbl_header.configure(text=titles[step])

        self.btn_prev.pack(side="left") if step > 1 else self.btn_prev.pack_forget()
        if step < 5:
            self.btn_next.pack(side="right")
            self.btn_finish.pack_forget()
        else:
            self.btn_next.pack_forget()
            self.btn_finish.pack(side="right")

    def prev_step(self): self.show_step(self.current_step - 1)
    def next_step(self): self.show_step(self.current_step + 1)

    def finish_wizard(self):
        for pt in self.data_store['unique_pts']:
            self.data_store['config'][pt]['img'] = ""
            
        if hasattr(self, 'image_to_point'):
            for img_name, pt in self.image_to_point.items():
                if pt: 
                    self.data_store['config'][pt]['img'] = os.path.join(self.img_folder, img_name)

        req = sanitize_filename(self.data_store['req'])
        titre = sanitize_filename(self.data_store['titre'])
        folder_name = "Dossier_ANCFCC"
        if req and titre: folder_name = f"Dossier_Req_{req}_Titre_{titre}"
        elif req: folder_name = f"Dossier_Req_{req}"
        elif titre: folder_name = f"Dossier_Titre_{titre}"

        messagebox.showinfo("Dossier de sortie", f"Où voulez-vous créer le dossier final : '{folder_name}' ?")
        base_dir = filedialog.askdirectory(title="Choisir l'emplacement")
        if not base_dir: return

        final_folder = os.path.join(base_dir, folder_name)
        os.makedirs(final_folder, exist_ok=True)

        self.loading_window = ctk.CTkToplevel(self)
        self.loading_window.title("Traitement en cours...")
        self.loading_window.geometry("400x150")
        self.loading_window.grab_set()
        
        ctk.CTkLabel(self.loading_window, text="⏳ Téléchargement des cartes et création des PDFs...\nVeuillez patienter (cela peut prendre du temps).", font=("Arial", 12, "bold")).pack(pady=20)
        self.progressbar = ctk.CTkProgressBar(self.loading_window, mode="indeterminate", width=300)
        self.progressbar.pack(pady=10)
        self.progressbar.start()
        
        self.update()
        self.after(100, lambda: self.execute_pdf_generation(final_folder))

    def execute_pdf_generation(self, final_folder):
        sd_val, prop_val, nat_val, req_val, titre_val, cad_val = self.data_store['sd'], self.data_store['prop'], self.data_store['nat'], self.data_store['req'], self.data_store['titre'], self.data_store['cadastre']

        try:
            msgs = []
            
            for det_type, data in self.data_store['determinations'].items():
                det_filename = sanitize_filename(det_type).replace(" ", "_")
                
                path_global = os.path.join(final_folder, f"Rapport_Global_{det_filename}.pdf")
                pdf_global = ANCFCC_PDF(det_type, sd_val, prop_val, nat_val, req_val, titre_val, cad_val)
                pdf_global.add_page()
                pdf_global.create_table(data)
                pdf_global.output(path_global)
                msgs.append(f"📄 {os.path.basename(path_global)}")

                if det_type == "Coord. définitives":
                    data_anciens, data_nouveaux = [], []
                    for row in data:
                        if row[0].strip() != "":
                            pt = row[0].strip()
                            data_anciens.append([pt, row[2], row[3], self.data_store['config'][pt]['ref'], self.data_store['config'][pt]['silh'], self.data_store['config'][pt]['img']])
                        if row[1].strip() != "":
                            pt = row[1].strip()
                            data_nouveaux.append([pt, row[2], row[3], self.data_store['config'][pt]['ref'], self.data_store['config'][pt]['silh'], self.data_store['config'][pt]['img']])

                    if data_anciens:
                        path_anc = os.path.join(final_folder, f"Rapport_Anciens_{det_filename}.pdf")
                        pdf_anc = FICHE_SIGNALETIQUE_PDF("DEF_ANCIENS", sd_val, prop_val, nat_val, req_val, titre_val, cad_val)
                        pdf_anc.add_page()
                        pdf_anc.create_table_and_fiches(data_anciens)
                        pdf_anc.output(path_anc)
                        msgs.append(f"📸 {os.path.basename(path_anc)}")

                    if data_nouveaux:
                        path_nouv = os.path.join(final_folder, f"Rapport_Nouveaux_{det_filename}.pdf")
                        pdf_nouv = FICHE_SIGNALETIQUE_PDF("DEF_NOUVEAUX", sd_val, prop_val, nat_val, req_val, titre_val, cad_val)
                        pdf_nouv.add_page()
                        pdf_nouv.create_table_and_fiches(data_nouveaux)
                        pdf_nouv.output(path_nouv)
                        msgs.append(f"📸 {os.path.basename(path_nouv)}")

            # Generate observations PDF if data exists
            if self.data_store.get('observations'):
                path_obs = os.path.join(final_folder, "RAPPORT_OBSERVATIONS.pdf")
                pdf_obs = OBSERVATIONS_PDF(sd_val, prop_val, nat_val, req_val, titre_val, cad_val)
                pdf_obs.add_page()
                pdf_obs.create_table(self.data_store['observations'])
                pdf_obs.output(path_obs)
                msgs.append(f"📋 {os.path.basename(path_obs)}")

            self.loading_window.destroy()
            os.startfile(final_folder)
            messagebox.showinfo("Félicitations !", f"Dossier généré avec succès dans :\n{final_folder}\n\nFichiers créés :\n" + "\n".join(msgs))
            
            for var in self.html_vars.values(): var.set("")
            self.data_store['determinations'] = {}
            self.data_store['unique_pts'] = []
            self.data_store['config'] = {}
            self.show_step(1)

        except Exception as e:
            if hasattr(self, 'loading_window') and self.loading_window.winfo_exists():
                self.loading_window.destroy()
            messagebox.showerror("Erreur Fatale", f"Un problème est survenu :\n{e}")
