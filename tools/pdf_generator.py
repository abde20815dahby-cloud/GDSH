import os
from fpdf import FPDF
from tools.utils import get_exif_date, sanitize_filename, MODULES_OK
from tools.map_engine import get_satellite_map

# ==========================================
# 3.A. الرابور المجموع 6 خانات (D1, D2, DEF)
# ==========================================
class ANCFCC_PDF(FPDF):
    def __init__(self, determination_type, sd_ref="", propriete="", nature="", requisition="", titre="", cadastre=""):
        super().__init__()
        self.determination_type = determination_type
        self.sd_ref = sd_ref
        self.propriete = propriete
        self.nature = nature
        self.requisition = requisition
        self.titre = titre
        self.cadastre = cadastre
        self.set_margins(left=11.5, top=20, right=11.5)
        self.set_auto_page_break(auto=True, margin=15)
        times_path, times_i_path = r"C:\Windows\Fonts\times.ttf", r"C:\Windows\Fonts\timesi.ttf"
        if os.path.exists(times_path) and os.path.exists(times_i_path):
            self.add_font("TimesNewRoman", "", times_path)
            self.add_font("TimesNewRoman", "I", times_i_path)
            self.font_title = "TimesNewRoman"
        else: self.font_title = "Times"
        lucida_path = r"C:\Windows\Fonts\lucon.ttf"
        if os.path.exists(lucida_path):
            self.add_font("LucidaConsole", "", lucida_path)
            self.font_mono = "LucidaConsole"
            self.has_lucida = True
        else:
            self.font_mono = "Courier"
            self.has_lucida = False

    def header(self):
        self.set_font(self.font_title, "", 10) 
        self.set_xy(170, 5) 
        self.cell(30, 5, f"Page {self.page_no()}", align="R")
        left_margin, line_h = 10, 4.4 
        self.set_font(self.font_title, "", 10) 
        self.set_xy(left_margin, 10)
        self.cell(40, line_h, "Agence Nationale", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, "de la Conservation", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, "Foncière, du Cadastre", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, "et de la Cartographie", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, "---------", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, "Service du Cadastre", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_x(left_margin)
        self.cell(40, line_h, self.cadastre, align="C", new_x="LMARGIN", new_y="NEXT")

        self.set_xy(65, 11) 
        self.set_font(self.font_title, "", 18) 
        self.cell(80, 8, "COORDONNEES ISSUES", align="C", new_x="LMARGIN", new_y="NEXT")
        det_val = self.determination_type
        if "1ere" in det_val or "2eme" in det_val or "3eme" in det_val:
            parts = det_val.split(" ", 1)
            titre_det = f"DE LA {parts[0]} {parts[1].upper().replace('É', 'E').replace('È', 'E')}" if len(parts) == 2 else f"DE LA {det_val.upper().replace('É', 'E')}"
        elif "définitives" in det_val.lower(): titre_det = "DES COORDONNEES DEFINITIVES"
        else: titre_det = f"DE LA {det_val.upper().replace('É', 'E')}"
        self.set_x(65)
        self.cell(80, 8, titre_det, align="C")

        circle_size, circle_x, circle_y = 13.5, 163.5, 12.0     
        self.set_draw_color(255, 0, 0) 
        self.set_line_width(0.25) 
        self.ellipse(circle_x, circle_y, circle_size, circle_size) 
        cx, cy = circle_x + (circle_size / 2), circle_y + (circle_size / 2) 
        self.set_font(self.font_mono, "", 12) 
        self.set_text_color(255, 0, 0) 
        sd_val = str(self.sd_ref).strip()
        top_text = f"SD{sd_val}" if sd_val else "SD"
        top_width = self.get_string_width(top_text)
        self.text(cx - (top_width / 2), cy - 0.5, top_text) 
        line_w = max(7, top_width + 1) 
        self.set_line_width(0.25)
        self.line(cx - (line_w / 2), cy + 1.5, cx + (line_w / 2), cy + 1.5)
        self.set_draw_color(0, 0, 0) 
        self.set_text_color(0, 0, 0) 

        def print_info(label, value, y_pos, x_label, x_val, w_val=0):
            self.set_xy(x_label, y_pos)
            self.set_font(self.font_title, "I", 10)
            self.cell(x_val - x_label, 4.4, label, align="L")
            self.set_xy(x_val, y_pos)
            self.set_font(self.font_title, "", 10)
            self.set_left_margin(x_val)
            self.multi_cell(w_val, 4.4, str(value), align="L")
            self.set_left_margin(11.5)
            return self.get_y()

        current_y = 33 
        current_y = print_info("Propriété dite :", self.propriete, current_y, 63, 94.5)
        current_y = print_info("Nature de l'affaire :", self.nature, current_y, 63, 94.5)
        req_start_y = current_y
        req_end_y = print_info("Réquisition :", self.requisition, req_start_y, 63, 94.5, 35.5)
        titre_end_y = print_info("Titre :", self.titre, req_start_y, 130, 142)

        table_start_y = max(54, max(req_end_y, titre_end_y) + 4) 
        self.set_xy(11.5, table_start_y)
        self.set_font(self.font_mono, "", 11) 
        col_widths = [32, 35, 35, 35, 25, 25] 
        sigma = "σ" if self.has_lucida else "S"
        headers = ["Point Ancien", "Point Nouveau", "X (m)", "Y (m)", f"{sigma} X (m)", f"{sigma} Y (m)"]
        for i, header_txt in enumerate(headers):
            if i < 5: self.cell(col_widths[i], 8.1, header_txt, border=1, align="C", new_x="RIGHT", new_y="TOP")
            else: self.cell(col_widths[i], 8.1, header_txt, border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    def create_table(self, data):
        self.set_font(self.font_mono, "", 11)
        col_widths = [32, 35, 35, 35, 25, 25]
        for row in data:
            self.set_x(11.5)
            for i, item in enumerate(row):
                align = "L" if i in [0, 1] else "C"
                display_item = f" {item}" if align == "L" and item else str(item)
                if i < 5: self.cell(col_widths[i], 8.1, display_item, border=1, align=align, new_x="RIGHT", new_y="TOP")
                else: self.cell(col_widths[i], 8.1, display_item, border=1, align=align, new_x="LMARGIN", new_y="NEXT")


# ==========================================
# 3.B. كلاس FICHE SIGNALETIQUE (الصور ANCIENS / NOUVEAUX)
# ==========================================
class FICHE_SIGNALETIQUE_PDF(FPDF):
    def __init__(self, determination_type, sd_ref="", propriete="", nature="", requisition="", titre="", cadastre=""):
        super().__init__()
        self.determination_type = determination_type
        self.sd_ref = sd_ref
        self.propriete = propriete
        self.nature = nature
        self.requisition = requisition
        self.titre = titre
        self.cadastre = cadastre 
        self.is_drawing_table = True 
        
        self.set_margins(left=11.5, top=20, right=11.5)
        self.set_auto_page_break(auto=True, margin=15)
        
        times_path, times_i_path = r"C:\Windows\Fonts\times.ttf", r"C:\Windows\Fonts\timesi.ttf"
        if os.path.exists(times_path) and os.path.exists(times_i_path):
            self.add_font("TimesNewRoman", "", times_path)
            self.add_font("TimesNewRoman", "I", times_i_path)
            self.add_font("TimesNewRoman", "B", r"C:\Windows\Fonts\timesbd.ttf")
            self.font_title = "TimesNewRoman"
        else: self.font_title = "Times"
            
        lucida_path = r"C:\Windows\Fonts\lucon.ttf"
        if os.path.exists(lucida_path):
            self.add_font("LucidaConsole", "", lucida_path)
            self.font_mono = "LucidaConsole"
        else: self.font_mono = "Courier"

    def header(self):
        if self.is_drawing_table:
            self.set_font(self.font_title, "", 10) 
            self.set_xy(170, 5) 
            self.cell(30, 5, f"Page {self.page_no()}", align="R")
            left_margin, line_h = 10, 4.4 
            self.set_font(self.font_title, "", 10) 
            self.set_xy(left_margin, 10)
            self.cell(40, line_h, "Agence Nationale", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, "de la Conservation", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, "Foncière, du Cadastre", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, "et de la Cartographie", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, "---------", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, "Service du Cadastre", align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_x(left_margin)
            self.cell(40, line_h, self.cadastre, align="C", new_x="LMARGIN", new_y="NEXT")

            self.set_xy(65, 11) 
            self.set_font(self.font_title, "", 18) 
            if self.determination_type == "DEF_ANCIENS":
                self.cell(80, 8, "LISTE DES COORDONNEES", align="C", new_x="LMARGIN", new_y="NEXT")
                self.set_x(65)
                self.cell(80, 8, "DES POINTS ANCIENS", align="C")
            else:
                self.cell(80, 8, "LISTE DES COORDONNEES", align="C", new_x="LMARGIN", new_y="NEXT")
                self.set_x(65)
                self.cell(80, 8, "DES POINTS NOUVEAUX", align="C")

            circle_size, circle_x, circle_y = 13.5, 163.5, 12.0     
            self.set_draw_color(255, 0, 0) 
            self.set_line_width(0.25) 
            self.ellipse(circle_x, circle_y, circle_size, circle_size) 
            cx, cy = circle_x + (circle_size / 2), circle_y + (circle_size / 2) 
            self.set_font(self.font_mono, "", 12) 
            self.set_text_color(255, 0, 0) 
            sd_val = str(self.sd_ref).strip()
            top_text = f"SD{sd_val}" if sd_val else "SD"
            top_width = self.get_string_width(top_text)
            self.text(cx - (top_width / 2), cy - 0.5, top_text) 
            line_w = max(7, top_width + 1) 
            self.line(cx - (line_w / 2), cy + 1.5, cx + (line_w / 2), cy + 1.5)
            self.set_draw_color(0, 0, 0) 
            self.set_text_color(0, 0, 0) 

            def print_info(label, value, y_pos, x_label, x_val, w_val=0):
                self.set_xy(x_label, y_pos)
                self.set_font(self.font_title, "I", 10)
                self.cell(x_val - x_label, 4.4, label, align="L")
                self.set_xy(x_val, y_pos)
                self.set_font(self.font_title, "", 10)
                self.set_left_margin(x_val)
                self.multi_cell(w_val, 4.4, str(value), align="L")
                self.set_left_margin(11.5)
                return self.get_y()

            current_y = 33 
            current_y = print_info("Propriété dite :", self.propriete, current_y, 63, 94.5)
            current_y = print_info("Nature de l'affaire :", self.nature, current_y, 63, 94.5)
            req_start_y = current_y
            req_end_y = print_info("Réquisition :", self.requisition, req_start_y, 63, 94.5, 35.5)
            titre_end_y = print_info("Titre :", self.titre, req_start_y, 130, 142)

            table_start_y = max(54, max(req_end_y, titre_end_y) + 4) 
            self.set_xy(11.5, table_start_y)
            self.set_font(self.font_mono, "", 11) 
            col_widths = [30, 38, 38, 45, 36] 
            headers = ["ID", "X (m)", "Y (m)", "Référence", "Silhouette"]
            for i, header_txt in enumerate(headers):
                if i < 4: self.cell(col_widths[i], 8.1, header_txt, border=1, align="C", new_x="RIGHT", new_y="TOP")
                else: self.cell(col_widths[i], 8.1, header_txt, border=1, align="C", new_x="LMARGIN", new_y="NEXT")
        else:
            self.set_y(15)

    def create_table_and_fiches(self, data):
        self.is_drawing_table = True
        self.set_font(self.font_mono, "", 11)
        col_widths = [30, 38, 38, 45, 36]
        row_height = 8.1
        
        for row in data:
            self.set_x(11.5)
            for i in range(5):
                align = "L" if i in [0, 3] else "C"
                val = row[4] if i == 4 else row[i] 
                display_item = f" {val}" if align == "L" and val else str(val)
                
                if i < 4: self.cell(col_widths[i], row_height, display_item, border=1, align=align, new_x="RIGHT", new_y="TOP")
                else: self.cell(col_widths[i], row_height, display_item, border=1, align=align, new_x="LMARGIN", new_y="NEXT")

        images_data = [row for row in data if len(row) > 5 and row[5] and os.path.exists(row[5])]
        
        if images_data:
            self.is_drawing_table = False 
            is_ancien = "ANCIENS" in self.determination_type
            
            for row in images_data:
                self.add_page() 
                pt_id, x_str, y_str, ref, silh, img_path = row[0], row[1], row[2], row[3], row[4], row[5]
                
                self.set_font(self.font_title, "B", 13)
                self.cell(0, 6, "DOSSIER DE DENSIFICATION GPS", align="C", new_x="LMARGIN", new_y="NEXT")
                self.set_font(self.font_title, "", 16)
                self.cell(0, 8, "FICHE SIGNALETIQUE", align="C", new_x="LMARGIN", new_y="NEXT")
                
                self.ln(2)
                self.set_font(self.font_title, "I", 9)
                self.cell(0, 6, "* Immatriculation des terrains objet de délimitations Administratives homologuées *", align="C", new_x="LMARGIN", new_y="NEXT")
                self.ln(4)
                
                start_x = 20
                self.set_x(start_x)
                self.set_font(self.font_title, "B", 10)
                
                self.cell(40, 10, f"POINT : {pt_id}", border=1, align="C")
                curr_x, curr_y = self.get_x(), self.get_y()
                self.cell(60, 5, f"X(m)= {x_str}", border="LTR", align="C", new_x="LMARGIN", new_y="NEXT")
                self.set_xy(curr_x, curr_y + 5)
                self.cell(60, 5, f"Y(m)= {y_str}", border="LBR", align="C")
                
                self.set_xy(curr_x + 60, curr_y)
                nature_label = "Matérialisation" if is_ancien else "Nature"
                self.cell(50, 10, f"{nature_label} : {silh}", border=1, align="C", new_x="LMARGIN", new_y="NEXT")
                
                self.rect(start_x, self.get_y(), 150, 220)
                
                if is_ancien:
                    img_w = 140
                    try:
                        from PIL import Image
                        with Image.open(img_path) as img_temp:
                            w_px, h_px = img_temp.size
                            aspect = h_px / w_px
                        img_h = img_w * aspect
                        if img_h > 180:
                            img_h = 180
                            img_w = img_h / aspect
                        
                        img_x = start_x + (150 - img_w) / 2
                        img_y = self.get_y() + 5
                        self.image(img_path, x=img_x, y=img_y, w=img_w, h=img_h)
                        
                        date_str = get_exif_date(img_path)
                        self.set_xy(start_x + 2, self.get_y() + 205)
                        self.set_font(self.font_title, "BI", 11)
                        self.cell(0, 10, f"Date de Prise de vue : {date_str}", align="L")
                        self.set_y(self.get_y() + 10)
                    except Exception as e: pass

                else:
                    self.set_x(start_x)
                    self.set_font(self.font_title, "IU", 11)
                    self.cell(0, 8, "   Photo :", align="L", new_x="LMARGIN", new_y="NEXT")
                    
                    img_w, img_h = 120, 90
                    img_x = start_x + (150 - img_w) / 2
                    img_y = self.get_y() + 2
                    try: self.image(img_path, x=img_x, y=img_y, w=img_w, h=img_h)
                    except: pass
                    
                    sep_y = img_y + img_h + 5
                    self.line(start_x, sep_y, start_x + 150, sep_y)
                    
                    self.set_xy(start_x, sep_y + 2)
                    self.set_font(self.font_title, "IU", 11)
                    self.cell(0, 8, "   Situation sur fond Google :", align="C", new_x="LMARGIN", new_y="NEXT")
                    
                    sat_w, sat_h = 140, 95
                    sat_x = start_x + (150 - sat_w) / 2
                    sat_y = self.get_y() + 2
                    
                    try:
                        x_f = float(x_str.replace(',', '.'))
                        y_f = float(y_str.replace(',', '.'))
                        
                        map_filename = f"map_temp_{sanitize_filename(pt_id)}.jpg"
                        sat_path = get_satellite_map(x_f, y_f, map_filename)
                        
                        if sat_path and os.path.exists(sat_path):
                            self.image(sat_path, x=sat_x, y=sat_y, w=sat_w, h=sat_h)
                            os.remove(sat_path) 
                        else:
                            self.set_xy(sat_x, sat_y + 40)
                            self.set_font(self.font_title, "", 10)
                            self.cell(sat_w, 10, "(Image Satellite non disponible. Vérifiez internet ou pyproj)", align="C")
                    except Exception as e:
                        print("Map error:", e)


# 3.C. كلاس RAPPORT D'OBSERVATIONS GPS
# ==========================================
class OBSERVATIONS_PDF(FPDF):
    def __init__(self, sd_ref="", propriete="", nature="", requisition="", titre="", cadastre=""):
        super().__init__(orientation='L') # Landscape mode is crucial here
        self.sd_ref = sd_ref
        self.propriete = propriete
        self.nature = nature
        self.requisition = requisition
        self.titre = titre
        self.cadastre = cadastre
        self.set_margins(left=11.5, top=15, right=11.5)
        self.set_auto_page_break(auto=True, margin=15)
        
        import os
        times_path, times_i_path = r"C:\Windows\Fonts\times.ttf", r"C:\Windows\Fonts\timesi.ttf"
        if os.path.exists(times_path) and os.path.exists(times_i_path):
            self.add_font("TimesNewRoman", "", times_path)
            self.add_font("TimesNewRoman", "I", times_i_path)
            self.add_font("TimesNewRoman", "B", r"C:\Windows\Fonts\timesbd.ttf")
            self.font_title = "TimesNewRoman"
        else: self.font_title = "Times"
        
        lucida_path = r"C:\Windows\Fonts\lucon.ttf"
        if os.path.exists(lucida_path):
            self.add_font("LucidaConsole", "", lucida_path)
            self.font_mono = "LucidaConsole"
        else:
            self.font_mono = "Courier"

    def header(self):
        self.set_font(self.font_title, "B", 11)
        self.cell(0, 5, "Royaume du Maroc", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font(self.font_title, "", 10)
        self.cell(0, 5, "AGENCE NATIONALE", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, "DE LA CONSERVATION FONCIERE", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, "DE CADASTRE ET DE LA CARTOGRAPHIE", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, "DIRECTION DU CADASTRE", align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 5, f"Service du Cadastre {self.cadastre}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

        def print_info(label, value):
            self.set_font(self.font_title, "B", 11)
            self.cell(self.get_string_width(label) + 2, 6, label, align="L")
            self.set_font(self.font_title, "", 11)
            self.cell(0, 6, str(value), align="L", new_x="LMARGIN", new_y="NEXT")

        print_info("Propriété dite :", self.propriete)
        print_info("Réquisition N° :", self.requisition)
        print_info("Nature de l'affaire :", self.nature)
        
        # Defining sd_text properly before using it
        sd_val = str(self.sd_ref).strip()
        sd_text = f"SD{sd_val} GPS" if sd_val else "SD GPS"
        print_info("Nature du dossier déposé :", sd_text)
        self.ln(3)

        self.set_font(self.font_title, "BU", 14)
        self.cell(0, 8, "RAPPORT D'OBSERVATIONS", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

        self.set_font(self.font_title, "B", 9)
        col_widths = [16, 38, 38, 20, 35, 18, 48, 16, 45] 
        headers = ["ID du point", "Heure de démarrage", "Heure de fin", "Méthode", "Nom du fichier", "Hauteur", "Méthode ant.", "Fabricant ant.", "Type ant."]
        for i, header_txt in enumerate(headers):
            if i < 8: 
                self.cell(col_widths[i], 8, header_txt, border=1, align="C", new_x="RIGHT", new_y="TOP")
            else: 
                self.cell(col_widths[i], 8, header_txt, border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    def create_observations_table(self, data):
        self.set_font(self.font_mono, "", 10)
        col_widths = [25, 30, 35, 25, 25, 30, 35, 40, 35]
        row_height = 7.0
        
        for row in data:
            if len(row) >= 9:
                self.set_x(11.5)
                for i, item in enumerate(row):
                    if i < len(col_widths) - 1:
                        align = "L" if i == 0 else "C"
                        display_item = f" {item}" if align == "L" and item else str(item)
                        self.cell(col_widths[i], row_height, display_item, border=1, align=align, new_x="RIGHT", new_y="TOP")
                    else:
                        align = "L"
                        display_item = f" {item}" if align == "L" and item else str(item)
                        self.cell(col_widths[i], row_height, display_item, border=1, align=align, new_x="LMARGIN", new_y="NEXT")
