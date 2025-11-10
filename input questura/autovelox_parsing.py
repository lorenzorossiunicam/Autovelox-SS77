import re
import csv
import glob
from pypdf import PdfReader
import os

# --- DIZIONARIO DI MAPPATURA (DA MANTENERE AGGIORNATO) ---
# Mappa i chilometraggi della SS77 alle coordinate Lat/Lon.
# E' l'unica parte da mantenere aggiornata se appaiono nuovi Km.
COORDINATE_SS77 = {
    '39+590': ('43.098286', '13.124170', 'Muccia-Camerino'),
    '58+600': ('43.13975105386663', '13.179096431861769', 'Caccamo'),
    '77+270': ('43.23024020241991', '13.34886667294017', 'IP Tolentino'),
    '79+070': ('43.23408342999348', '13.369898195888844', 'Pollenza fisso'),
    '85+100': ('43.250902405641185', '13.438738195670528', 'Tamoil Sforzacosta'),
    '102+400': ('43.27672176862505', '13.647313439395337', 'Montecosaro Delta Motors'), # Aggiunto il km 102+400
    '104+200': ('43.3551', '13.7846', 'AGIP Civitanova'),
    '104+400': ('43.3548', '13.7871', 'AGIP Civitanova'),
    # Aggiungi qui eventuali nuovi Km:
    # 'NUOVO_KM': ('LATITUDINE', 'LONGITUDINE') 
}
# -----------------------------------------------------------

def extract_data_from_pdf(pdf_path):
    # ... (Il codice per l'estrazione rimane lo stesso) ...
    # Ometto il codice per brevità, ma usa la versione finale e corretta del passo precedente.
    # ...
    
    # La parte di estrazione che hai già (con la regex robusta)
    # è inclusa qui.
    
    # --- Estrazione del testo da PDF (come prima) ---
    try:
        reader = PdfReader(pdf_path)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Errore durante la lettura di {pdf_path}: {e}")
        return []

    day_pattern = re.compile(
        r'^\s*(\d{1,2})\.(.*?)(?=^\s*\d{1,2}\.|\Z)',
        re.DOTALL | re.MULTILINE
    )
    
    entry_pattern = re.compile(
        r'km\.?\s*(\d{1,3}\+\d{1,3})'   
        r'\s+'                          
        r'(monti\s*-\s*mare|mare\s*-\s*monti)' 
        r'\s+'                          
        r'(h\.\s*\d{2}\.\d{2}[-/\u2013]\d{2}\.\d{2})', 
        re.IGNORECASE 
    )
    # ----------------------------------------------------
    
    found_data = []
    
    for day_match in day_pattern.finditer(full_text):
        day = day_match.group(1).strip()
        text_block = day_match.group(2)
        
        for entry_match in entry_pattern.finditer(text_block):
            km = entry_match.group(1)
            direction_raw = entry_match.group(2).lower()
            time_raw = entry_match.group(3).lower()
            
            clean_direction = re.sub(r'\s*-\s*', '-', direction_raw)
            clean_time = re.sub(r'\s*', '', time_raw)
            
            # --- NUOVO: Mappatura delle Coordinate ---
            
            lat, lon = '', ''
            if km in COORDINATE_SS77:
                lat, lon, name = COORDINATE_SS77[km]
            else:
                print(f"⚠️ Avviso: Coordinate non trovate per il Km {km}. Lasciate vuote.")
            
            # Aggiunge le nuove colonne alla riga di dati
            data_row = [day, clean_direction, km, clean_time, lat, lon, name]
            found_data.append(data_row)
    
    print(f"Trovate {len(found_data)} voci valide in totale.")
    return found_data

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_files = glob.glob(os.path.join(script_dir, "*.pdf"))
    
    if not pdf_files:
        print("Nessun file PDF trovato nella cartella.")
        return

    all_results = []
    for pdf_file in pdf_files:
        all_results.extend(extract_data_from_pdf(pdf_file))
    
    if not all_results:
        print("Nessun dato estratto. Il file CSV non sarà creato.")
        return

    csv_path = os.path.join(script_dir, "../autovelox_calendario_geolocalizzato.csv")
    try:
        with open(csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # INTESTAZIONE AGGIORNATA
            writer.writerow(['Giorno', 'Direzione', 'Kilometraggio', 'Orario', 'Latitudine', 'Longitudine', 'Nome'])
            writer.writerows(all_results)
        
        print("\n--- ✅ Successo! ---")
        print(f"Tutti i dati sono stati salvati in: {csv_path}")
    
    except IOError as e:
        print(f"Errore durante la scrittura del file CSV: {e}")

if __name__ == "__main__":
    main()