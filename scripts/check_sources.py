
import json
import os
import time
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "reports" / "source_checks_compact.json"

TICKERS = ["TSLA", "AAPL", "1810.HK"]
START = date(2026, 4, 1)
END = date(2026, 10, 22)


def request_json(url):
    request = Request(url, headers={"User-Agent": "LaSalle-RA1-source-check/1.0"})
    try:
        with urlopen(request, timeout=30) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raw_body = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw_body)
        except Exception:
            body = {"message": raw_body[:1000] or str(exc)}
        return exc.code, body
    except (URLError, TimeoutError) as exc:
        return None, {"message": str(exc)}


def summarize(provider, ticker, status, data):
    dates = []
    fields = []
    message = None

    if provider == "Alpha Vantage":
        series = data.get("Time Series (Daily)")
        if isinstance(series, dict):
            dates = [
                d for d in series
                if START.isoformat() <= d <= END.isoformat()
            ]
            if series:
                fields = list(next(iter(series.values())).keys())
        else:
            message = (
                data.get("Note")
                or data.get("Information")
                or data.get("Error Message")
                or "La respuesta no contiene una serie diaria."
            )
    else:
        if isinstance(data, list):
            valid = [
                row for row in data
                if isinstance(row, dict) and row.get("date")
            ]
            dates = [
                row["date"] for row in valid
                if START.isoformat() <= row["date"] <= END.isoformat()
            ]
            if valid:
                fields = list(valid[0].keys())
        else:
            message = (
                data.get("Error Message")
                or data.get("message")
                or data.get("Error")
                or "La respuesta no contiene una lista de precios."
            )

    return {
        "provider": provider,
        "ticker": ticker,
        "http_status": status,
        "records_in_requested_period": len(dates),
        "first_date": min(dates) if dates else None,
        "last_date": max(dates) if dates else None,
        "fields": fields,
        "message": str(message)[:500] if message else None
    }


def check_alpha(ticker, key):
    params = urlencode({
        "function": "TIME_SERIES_DAILY",
        "symbol": ticker,
        "outputsize": "compact",
        "apikey": key
    })
    status, data = request_json(
        "https://www.alphavantage.co/query?" + params
    )
    return summarize("Alpha Vantage", ticker, status, data)


def check_fmp(ticker, key):
    params = urlencode({
        "symbol": ticker,
        "from": START.isoformat(),
        "to": END.isoformat(),
        "apikey": key
    })
    status, data = request_json(
        "https://financialmodelingprep.com/stable/historical-price-eod/full?"
        + params
    )
    return summarize("FMP", ticker, status, data)


def main():
    keys = {
        "Alpha Vantage": os.getenv("ALPHA_VANTAGE_API_KEY"),
        "FMP": os.getenv("FMP_API_KEY")
    }
    if not all(keys.values()):
        raise RuntimeError("Falta alguna clave API en las variables de entorno.")

    results = []
    for ticker in TICKERS:
        print("Consultando Alpha Vantage:", ticker)
        try:
            results.append(check_alpha(ticker, keys["Alpha Vantage"]))
        except Exception as exc:
            results.append({
                "provider": "Alpha Vantage",
                "ticker": ticker,
                "message": str(exc)[:500]
            })
        time.sleep(2)

        print("Consultando FMP:", ticker)
        try:
            results.append(check_fmp(ticker, keys["FMP"]))
        except Exception as exc:
            results.append({
                "provider": "FMP",
                "ticker": ticker,
                "message": str(exc)[:500]
            })
        time.sleep(2)

    report = {
        "period": {"from": START.isoformat(), "to": END.isoformat()},
        "tickers": TICKERS,
        "results": results
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    for item in results:
        print(
            item["provider"],
            item["ticker"],
            "| HTTP:", item.get("http_status"),
            "| registros:", item.get("records_in_requested_period"),
            "| mensaje:", item.get("message")
        )

    print("\nInforme guardado en:", OUTPUT)


if __name__ == "__main__":
    main()
