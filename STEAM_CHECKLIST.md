# Quantum Blink — Checklist per publicar a Steam

## 1. Empaquetar l'executable

```bash
pip install pyinstaller
pyinstaller QuantumBlink.spec
# El resultat és: dist/QuantumBlink.exe
```

Prova l'executable en una màquina sense Python instal·lat per verificar.

---

## 2. Assets gràfics requerits per Steam

| Asset                  | Mida (px)  | Format | Notes                              |
|------------------------|------------|--------|------------------------------------|
| Capsule (botiga)       | 460 × 215  | JPG    | Capçalera de la pàgina del joc     |
| Capsule (biblioteca)   | 231 × 87   | JPG    | Vista miniatura a la biblioteca    |
| Library capsule gran   | 600 × 900  | JPG    | Vista gran a la biblioteca         |
| Header image           | 460 × 215  | JPG    | Capçalera addicional               |
| Screenshots            | 1280 × 720 | JPG    | Mínim 5, màxim 20                  |
| Icona de l'app         | 256 × 256  | ICO    | Per a Windows (icon.ico)           |
| Trailer (opcional)     | 1280 × 720 | MP4    | Molt recomanable per a conversions |

> **Consell**: Usa les captures de pantalla existents (Captura_01.png, etc.) escalades.

---

## 3. Registre a Steam Direct

1. Crea compte a [store.steampowered.com/dev](https://store.steampowered.com/dev)
2. Paga la taxa de **100 USD** (Steam Direct fee, una sola vegada)
3. Omple el formulari de Steamworks:
   - Nom: **Quantum Blink**
   - Gènere: Indie / Educational / Puzzle
   - Descripció curta (150 char màx)
   - Descripció llarga (HTML bàsic)
   - Idiomes: Català (principal), Anglès
4. Puja els assets gràfics
5. Configura la pàgina de botiga
6. Envia per revisió (1-5 dies laborables)

---

## 4. Millores opcionals per a Steam

- [ ] **Achievements**: Integrar Steamworks SDK per a trofeus
  - "Primera victòria", "Ratxa de 6", "Zeeman Master", etc.
- [ ] **Steam Cloud**: Guardar ranking.json al núvol
- [ ] **Pantalla de crèdits**: Afegir estat CREDITS al joc
- [ ] **Versió visible**: Mostrar "v1.0.0" al menú principal
- [ ] **Idiomes**: Afegir strings en anglès per audiència global

---

## 5. Descripció suggerida per a Steam (anglès)

> **Quantum Blink** is an educational arcade game where you play as an electron
> in a hydrogen atom. Absorb photons to jump energy levels, then emit the correct
> spectral line to score — all based on real quantum mechanics.
>
> Features real hydrogen wave functions (|ψ|²) rendered in real-time, actual
> quantum selection rules (Δl = ±1), Doppler effect on photons, and the Zeeman
> effect for advanced players. Three difficulty levels: select n, (n,l), or (n,l,m).
