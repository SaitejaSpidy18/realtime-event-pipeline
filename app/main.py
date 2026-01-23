import os
from faust_streaming import App

app = App(
    os.environ.get("FAUST_APP_ID", "user-activity-processor"),
    broker=f"kafka://{os.environ.get('KAFKA_BROKERS', 'kafka:29092')}",
    store="memory://",
    web_host="0.0.0.0",
    web_port=6066,
    origin="app.main",
)

if __name__ == "__main__":
    app.main()
