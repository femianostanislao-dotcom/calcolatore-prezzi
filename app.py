from flask import Flask, render_template, request, jsonify, send_file
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from datetime import datetime
import os, tempfile

app = Flask(__name__)

# ---------------- CALCOLO ----------------

def calculate_all(data):
    results = []
    summaries = []

    for supplier in data:
        total_weight = sum(p['kg'] for inv in supplier['invoices'] for p in inv['products'] if not p['is_collo'])
        total_colli = sum(p['colli'] for inv in supplier['invoices'] for p in inv['products'] if p['is_collo'])

        trasporto_ivato = supplier['transport'] * (1 + supplier['transport_vat']/100)

        extra_logistica = sum(
            (inv['facchinaggio'] * (1 + inv['facchinaggio_vat']/100)) +
            (inv['pedane'] * (1 + inv['pedane_vat']/100))
            for inv in supplier['invoices']
        )

        quota_colli = total_colli * supplier['manual_transport']
        quota_trasporto = (trasporto_ivato + extra_logistica) - quota_colli
        incidenza = quota_trasporto / total_weight if total_weight > 0 else 0

        summaries.append((supplier['name'], total_weight, total_colli, quota_trasporto, incidenza))

        for inv in supplier['invoices']:
            for p in inv['products']:
                base_ivato = p['base'] * (1 + p['vat']/100)
                imballi_quota = ((p['packaging'] + p['confezioni']) * (1 + p['vat']/100)) / p['kg'] if p['kg'] > 0 else 0

                if p['is_collo']:
                    unit = base_ivato + supplier['manual_transport']
                    qty = p['colli']
                else:
                    unit = base_ivato + imballi_quota + incidenza
                    qty = p['kg']

                totale = unit * qty
                prezzo_collo = totale / p['colli'] if p['colli'] > 0 else 0

                results.append([
                    supplier['name'], p['name'], p['colli'], p['kg'],
                    round(unit,2), round(prezzo_collo,2), round(totale,2)
                ])

    return results, summaries

# ---------------- ROUTES ----------------

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/calculate", methods=["POST"])
def calculate():
    data = request.json
    results, summaries = calculate_all(data)
    return jsonify({"results": results, "summaries": summaries})

@app.route("/pdf", methods=["POST"])
def pdf():
    data = request.json
    results, summaries = calculate_all(data)

    filename = datetime.now().strftime("%d-%m-%y_%H.%M") + ".pdf"
    path = os.path.join(tempfile.gettempdir(), filename)

    styles = getSampleStyleSheet()
    elements = []

    for idx, (name, peso, colli, quota, inc) in enumerate(summaries):
        if idx > 0:
            elements.append(PageBreak())

        title = f"<b>Fornitore:</b> {name}<br/>Peso: {peso:.2f} kg | Colli: {colli:.2f}<br/>Quota trasporto: € {quota:.2f}<br/>Incidenza: € {inc:.4f}/kg"
        elements.append(Paragraph(title, styles['Title']))
        elements.append(Spacer(1,12))

        table_data = [["Articolo","Colli","Kg","€/Kg","€/Collo","Totale €"]]
        for r in results:
            if r[0] == name:
                table_data.append([r[1],r[2],r[3],f"{r[4]:.2f}",f"{r[5]:.2f}",f"{r[6]:.2f}"])

        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.lightgrey),
            ('GRID',(0,0),(-1,-1),0.5,colors.grey),
            ('ALIGN',(1,1),(-1,-1),'RIGHT'),
            ('FONT',(0,0),(-1,0),'Helvetica-Bold')
        ]))

        elements.append(table)

    SimpleDocTemplate(path, pagesize=A4).build(elements)
    return send_file(path, as_attachment=True)

# ---------------- AVVIO ----------------

if __name__ == "__main__":
    app.run(debug=True)
