# Presidential Group

Ιστοσελίδα για το Presidential Group: τέσσερα καταλύματα σε Λήμνο και Λέσβο.

- **Αρχική:** intro με αψίδα, 3D διαδραστικός χάρτης των δύο νησιών, ενότητες σε στυλ scroll-story.
- **Σελίδες καταλυμάτων:** `/lemnos-residences/`, `/sotiris-hotel/`, `/beach-villa/`, `/sea-view/` (οι παλιοί σύνδεσμοι `#beach-villa` κ.λπ. ανοίγουν τη σωστή σελίδα).

## Δομή

| Αρχείο | Περιεχόμενο |
|---|---|
| `index.html`, `<κατάλυμα>/index.html` | Οι έτοιμες σελίδες (παράγονται από το `build.py`). |
| `sitemap.xml`, `robots.txt`, `404.html` | Για τις μηχανές αναζήτησης (παράγονται από το `build.py`). |
| `assets/` | Υφές του χάρτη, εικονίδια και εικόνες κοινοποίησης (παράγονται από το `build.py`). |
| `photos/` | Οι φωτογραφίες, με τα ίδια ονόματα όπως στο iCloud. Δίπλα σε κάθε JPEG υπάρχουν `-800.webp` (κινητά) και `-1600.webp` (υπολογιστές). |
| `src/template.html` | Ο κώδικας της σελίδας (HTML, CSS, JavaScript). |
| `src/assets.json` | Ποια φωτογραφία μπαίνει σε κάθε ενότητα και σε κάθε κατάλυμα. |
| `src/islands.json` | Οι ακτογραμμές της Λήμνου και της Λέσβου. |
| `src/map-textures.json` | Υφές, ανάγλυφο και σύννεφα του χάρτη (δημιουργημένα με Higgsfield). |
| `src/seo.json` | Τίτλοι, περιγραφές και στοιχεία (διεύθυνση, συντεταγμένες, παροχές) για Google και social. |
| `src/prerender/` | Το περιεχόμενο κάθε σελίδας καταλύματος ως έτοιμο HTML, για τις μηχανές αναζήτησης. |

## Αλλαγές

Επεξεργάζεσαι τα αρχεία στο `src/` και τρέχεις:

```bash
python3 build.py
```

Για το demo (δεν εμφανίζεται στη Google):

```bash
python3 build.py --site https://skoutstudio.github.io/Presidential-Group-Demo/ --noindex --out ../presidential-group-demo
```

Το κανονικό domain είναι το `MAIN_SITE` στο `build.py` (https://presidentialgroup.gr/). Το αντίγραφο στο GitHub Pages (`python3 build.py` χωρίς `--site`) δείχνει με canonical στο domain, στέλνει τους επισκέπτες εκεί και δεν έχει δικό του sitemap, ώστε η Google να βλέπει μόνο το presidentialgroup.gr.

## Τοπική προβολή

Ο χάρτης χρειάζεται web server (δεν δουλεύει με διπλό κλικ στο αρχείο):

```bash
python3 -m http.server 8000
```

και ανοίγεις `http://localhost:8000`.

## Online

Η σελίδα είναι στατική και ανεβαίνει όπως είναι σε GitHub Pages, Netlify ή οποιοδήποτε hosting.

## Εκκρεμότητες

- Τα κείμενα είναι ενδεικτικά και θέλουν τα πραγματικά.
- Τα κουμπιά Booking.com χρειάζονται τα links κάθε καταλύματος.
- Ακριβείς τοποθεσίες για Beach Villa και Sea View.
- Αγγλική έκδοση (ετοιμάζεται).

## Ταξιδιωτικοί οδηγοί

Οι σελίδες `/lemnos/` και `/lesvos/` χτίζονται από το `src/guides.json` (κείμενα, παραλίες, αξιοθέατα, πού να μείνετε). Αλλάξτε το αρχείο και τρέξτε `python3 build.py`.

## Δημοσίευση (Cloudflare Pages)

Το site σερβίρεται από την Cloudflare (Worker `presidential-group`, static assets) από το branch `site`, που περιέχει μόνο τα έτοιμα αρχεία στο `public/` και το `wrangler.jsonc` (όχι τον κώδικα). Για να το ενημερώσετε:

```bash
./deploy.sh https://presidential-group.skoutioannis.workers.dev/
```

Όταν μπει το δικό σας domain, βάλτε αυτό στη θέση της διεύθυνσης (π.χ. `./deploy.sh https://presidentialgroup.gr/`).
