## Webes vezérlőfelület futtatása

Projekt gyökérből:

```bash
python3 -m pip install -e .
python3 -m pip install streamlit
streamlit run web_app.py
```

Mit tud:
- `sample_data` vagy `sample_data_stress` betöltése
- táblás adatmódosítás a böngészőben
- újratervezés `heuristic` vagy `cp_sat` ütemezővel
- eredmények megtekintése és CSV letöltése
