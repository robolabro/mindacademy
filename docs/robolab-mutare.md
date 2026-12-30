# Mutarea robolab.ro de pe DigitalOcean pe Railway

robolab.ro rulează în aceeași aplicație, același serviciu Railway și aceeași bază de
date ca mindacademy.ro. Domeniul decide ce site se vede (`robolab/middleware.py`).
Adminul este unul singur: mindacademy.ro/admin, secțiunea „Robolab.ro”.

Test local: `python manage.py runserver`, apoi http://robolab.localhost:8000

## Pași, în ordine

1. **Copie de siguranță** pe DigitalOcean: un snapshot al droplet-ului și un `pg_dump`
   al bazei. Conține date despre copii, deci nu se pune în repo.
2. **Merge** în `main`. Deploy-ul adaugă doar tabele noi `robolab_*` și conținutul
   inițial; tabelele mindacademy nu se modifică.
3. **Variabile Railway**: `ROBOLAB_RESEND_API_KEY` (cheie nouă) și, opțional,
   `ROBOLAB_BOOKING_URL` (Calendly). În Resend, domeniul `robolab.ro` trebuie verificat:
   se adaugă în Cloudflare doar înregistrările noi cerute, fără a schimba MX/SPF existente.
   Fără cheie, cererile se salvează, dar emailurile apar ca „Eșuat”.
4. **Previzualizare**: adaugă `nou.robolab.ro` ca domeniu custom în Railway și
   înregistrările cerute (CNAME, TXT) în Cloudflare. Nu e indexat de Google și nu trimite date de tracking.
   Verifică în Railway câte domenii custom permite planul.
5. **Test** pe `nou.robolab.ro`: o lecție demo și o înscriere; ambele emailuri ajung,
   iar cererile apar în admin.
6. **Comutare**: adaugă `www.robolab.ro` în Railway și schimbă în Cloudflare înregistrarea `www`.
   Pentru `robolab.ro` fără www, o regulă de redirect 301 spre `https://www.robolab.ro`.
   **Nu atinge înregistrările MX, SPF, DKIM**: de ele depinde emailul.
7. **După comutare**: retrimite `https://www.robolab.ro/sitemap.xml` în Search Console și verifică
   conversiile din Google Ads / GTM. Pagina de mulțumire este `/multumim/` și trimite evenimentul `robolab_lead`.
8. **Oprește DigitalOcean** abia după două săptămâni fără probleme. Revenirea înseamnă
   doar schimbarea înregistrării `www` la valoarea veche.

## Din specificație, neincluse la lansare

- Pagina de cursuri cu filtre pe nivel și categorie („versiunea 2”)
- Blogul (`/blog/` duce temporar la prima pagină)
- Factura generată automat
- Importul cererilor vechi din baza DigitalOcean
