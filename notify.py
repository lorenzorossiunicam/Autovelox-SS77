import csv
import os
import requests
from datetime import datetime

# --- CONFIGURAZIONE NOTIFICHE ---
NTFY_SERVER = 'https://ntfy.sh' 
# Usa lo stesso topic segreto scelto nello script precedente
NTFY_TOPIC = 'autoveloxSS77' 
CSV_FILE_PATH = 'autovelox_calendario_geolocalizzato.csv'
# --------------------------------

def send_ntfy_notification(title, message, priority=3):
    """
    Invia una notifica push tramite il server NTFY.
    """
    url = f"{NTFY_SERVER}/{NTFY_TOPIC}"
    
    headers = {
        'Title': title,
        'Priority': str(priority),
        'Tags': 'warning,police' 
    }
    
    try:
        response = requests.post(url, data=message.encode('utf-8'), headers=headers)
        response.raise_for_status()
        print(f"Notifica NTFY inviata con successo per il giorno {datetime.now().day}.")
    except requests.exceptions.RequestException as e:
        print(f"ERRORE invio notifica NTFY: {e}")

def get_daily_autovelox():
    """
    Legge il CSV e filtra le voci per il giorno corrente.
    """
    current_day = str(datetime.now().day)
    
    # Controlla se il CSV esiste
    if not os.path.exists(CSV_FILE_PATH):
        print(f"ERRORE: File CSV non trovato al percorso: {CSV_FILE_PATH}")
        return None

    daily_entries = []
    
    try:
        with open(CSV_FILE_PATH, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader) # Salta l'intestazione
            
            # --- MODIFICA CHIAVE QUI: Includere 'Nome' ---
            required_headers = ['Giorno', 'Direzione', 'Kilometraggio', 'Orario', 'Latitudine', 'Longitudine', 'Nome']
            
            # Mappa gli indici delle colonne per un accesso più facile
            try:
                # Verifica che tutte le intestazioni richieste siano presenti nell'header del file
                if not all(h in header for h in required_headers):
                    raise ValueError("Intestazioni mancanti")
                    
                col_indices = {name: header.index(name) for name in required_headers}
            except ValueError:
                print("ERRORE: Il file CSV non contiene tutte le intestazioni richieste.")
                print(f"Intestazioni trovate: {header}")
                print(f"Intestazioni richieste: {required_headers}")
                return None
            # ---------------------------------------------
                
            for row in reader:
                # Confronta il giorno nella prima colonna con il giorno attuale
                if row[col_indices['Giorno']] == current_day:
                    daily_entries.append({
                        'Nome': row[col_indices['Nome']],
                        'Km': row[col_indices['Kilometraggio']],
                        'Direzione': row[col_indices['Direzione']],
                        'Orario': row[col_indices['Orario']],
                        'Lat': row[col_indices['Latitudine']],
                        'Lon': row[col_indices['Longitudine']]
                    })
    except Exception as e:
        print(f"ERRORE durante la lettura del file CSV: {e}")
        return None

    return daily_entries

def main():
    entries = get_daily_autovelox()
    
    if entries is None:
        return # Errore già stampato da get_daily_autovelox
        
    if not entries:
        title = f"✅ Giorno {datetime.now().day}: Nessun Autovelox segnalato."
        message = "Oggi la SS77 è libera da postazioni fisse o mobili note (secondo il calendario)."
        send_ntfy_notification(title, message, priority=1) # Bassa priorità per non disturbare
        return

    # Se ci sono voci, prepara la notifica riassuntiva
    title = f"Autovelox SS77: Postazioni per Giorno {datetime.now().day}"
    message_parts = []
    
    for entry in entries:
        # Crea un link di Google Maps per ogni posizione
        map_link = f"https://www.google.com/maps/search/?api=1&query={entry['Lat']},{entry['Lon']}"
        
        message_parts.append(
            f"📍 {entry['Nome']} (Km {entry['Km']}) {entry['Direzione'].upper()}\n"
            f"⏰ Orario: {entry['Orario']}\n"
            f"🔗 Mappa: {map_link}"
        )
        
    final_message = "\n\n" + "\n---\n".join(message_parts)

    send_ntfy_notification(title, final_message, priority=5) # Alta priorità (suona)

if __name__ == "__main__":
    main()