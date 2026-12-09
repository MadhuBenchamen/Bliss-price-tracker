from streamlit.testing.v1 import AppTest

def test_app_runs():
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception, at.exception
    return at

if __name__ == "__main__":
    at = test_app_runs()
    print("tabs:", [t.label for t in at.tabs])
    print("metrics:", [(m.label, m.value) for m in at.metric])
    print("markdown sample:", [m.value[:90] for m in at.markdown][:6])
    # Profit tab: default product wash_lotion_set
    print("profit metric:", [(m.label, m.value) for m in at.metric if "makes" in m.label])
    # Enter prices: press save in download mode
    at.button[0].click().run()
    print("after save exceptions:", at.exception, "| warnings:", [w.value[:60] for w in at.warning])
    print("OK")
