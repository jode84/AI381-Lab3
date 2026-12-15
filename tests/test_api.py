"""API contract tests: what callers of the service can rely on."""


def test_health_reports_model_version(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert {"model_version", "data_file", "auc"} <= body.keys()


def test_predict_returns_a_probability(client, customer):
    response = client.post("/predict", json=customer)
    assert response.status_code == 200
    body = response.json()
    assert 0.0 <= body["churn_probability"] <= 1.0
    assert body["model_version"]


def test_invalid_input_is_rejected(client, customer):
    invalid_payloads = [
        {**customer, "contract": "weekly"},
        {**customer, "support_calls": -1},
        {**customer, "tenure_months": 121},
        {**customer, "monthly_charges": 0},
        {"tenure_months": 5},
    ]
    for payload in invalid_payloads:
        response = client.post("/predict", json=payload)
        assert response.status_code == 422


def test_risky_customer_scores_higher_than_loyal_customer(client):
    """A new, unhappy month-to-month customer should look riskier than a loyal one."""
    risky = {
        "tenure_months": 2,
        "monthly_charges": 110,
        "contract": "month-to-month",
        "internet_service": "fiber",
        "support_calls": 6,
    }
    loyal = {
        "tenure_months": 60,
        "monthly_charges": 40,
        "contract": "two-year",
        "internet_service": "dsl",
        "support_calls": 0,
    }
    risky_response = client.post("/predict", json=risky)
    loyal_response = client.post("/predict", json=loyal)
    assert risky_response.status_code == 200
    assert loyal_response.status_code == 200
    assert risky_response.json()["churn_probability"] > loyal_response.json()["churn_probability"]


def test_metrics_endpoint_exposes_prometheus_metrics(client, customer):
    client.post("/predict", json=customer)
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "churn_prediction_probability_bucket" in response.text


def test_request_counter_tracks_api_requests(client):
    before = client.get("/metrics").text
    response = client.get("/health")
    assert response.status_code == 200
    after = client.get("/metrics").text

    metric_prefix = 'http_requests_total{path="/health",status="200"}'

    def get_count(metrics_text):
        for line in metrics_text.splitlines():
            if line.startswith(metric_prefix):
                return float(line.split()[-1])
        return 0.0

    assert get_count(after) == get_count(before) + 1
