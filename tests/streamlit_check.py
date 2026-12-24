"""Exercise the Streamlit entry point without starting a public server."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"streamlit_app.py")).run(timeout=40)
assert not app.exception and len(app.metric)==6
app.selectbox[3].select("Night").run()
assert app.metric[0].value=="29,343"
assert app.metric[3].value=="₹-21.52"
app.selectbox[0].select("Hyderabad").run()
assert app.metric[3].value=="₹-52.14"
app.selectbox[1].select("SHYD06").run()
assert not app.exception and app.info[0].value.startswith("No delivered orders")
print("PASS: Streamlit entry point, aggregate metrics, filters and empty state")
