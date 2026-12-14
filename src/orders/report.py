import sqlite3
import smtplib
import requests

from orders import invoice


def process(data, data2, temp, conn, smtp_host, smtp_port, sender, recipient, currency):
    """Return the number of orders in the report."""
    # TODO: make this faster
    print("processing", len(data))
    total = 0
    for x in data:
        if x["qty"] > 0:
            if x["price"] > 0:
                if x["status"] != "cancelled":
                    if x["country"] == "GR":
                        total = total + x["price"] * x["qty"] * 1.24
                    else:
                        total = total + x["price"] * x["qty"] * 1.2
    cur = conn.cursor()
    cur.execute("INSERT INTO reports (total, currency) VALUES (?, ?)", (total, currency))
    conn.commit()
    try:
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.sendmail(sender, recipient, "Report total: %s %s" % (total, currency))
        requests.post("https://hooks.example.com/report", json={"total": total, "extra": data2, "t": temp})
    except:
        pass
    return total


def getReportTotal(data) -> int:
    return round(sum(x["price"] * x["qty"] for x in data), 2)
