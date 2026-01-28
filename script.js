function addSupplier() {
  const div = document.createElement("div");
  div.className = "box supplier";
  div.innerHTML = `
  <h2>Fornitore</h2>
  Nome <input class="s_name">
  Trasporto <input type=number class="s_tr">
  IVA% <input type=number class="s_trv">
  €/collo <input type=number class="s_manual">
  <button onclick="addInvoice(this)">➕ Fattura</button>
  <div class="invoices"></div>`;
  document.getElementById("suppliers").appendChild(div);
}

function addInvoice(btn){
  const div = document.createElement("div");
  div.className="box invoice";
  div.innerHTML=`
  <b>Fattura</b><br>
  Facchinaggio <input type=number class="i_fac">
  IVA% <input type=number class="i_facv">
  Pedane <input type=number class="i_ped">
  IVA% <input type=number class="i_pedv">
  <button onclick="addProduct(this)">➕ Prodotto</button>
  <div class="products"></div>`;
  btn.parentElement.querySelector(".invoices").appendChild(div);
}

function addProduct(btn){
  const div=document.createElement("div");
  div.className="box product";
  div.innerHTML=`
  Articolo <input class="p_name">
  Colli <input type=number class="p_colli">
  Kg <input type=number class="p_kg">
  Prezzo <input type=number class="p_base">
  IVA% <input type=number class="p_vat">
  Imballi <input type=number class="p_pack">
  Conf. <input type=number class="p_conf">
  A collo <input type=checkbox class="p_collo">`;
  btn.parentElement.querySelector(".products").appendChild(div);
}

function collectData(){
  return [...document.querySelectorAll(".supplier")].map(s=>({
    name:s.querySelector(".s_name").value,
    transport:+s.querySelector(".s_tr").value||0,
    transport_vat:+s.querySelector(".s_trv").value||0,
    manual_transport:+s.querySelector(".s_manual").value||0,
    invoices:[...s.querySelectorAll(".invoice")].map(i=>({
      facchinaggio:+i.querySelector(".i_fac").value||0,
      facchinaggio_vat:+i.querySelector(".i_facv").value||0,
      pedane:+i.querySelector(".i_ped").value||0,
      pedane_vat:+i.querySelector(".i_pedv").value||0,
      products:[...i.querySelectorAll(".product")].map(p=>({
        name:p.querySelector(".p_name").value,
        colli:+p.querySelector(".p_colli").value||0,
        kg:+p.querySelector(".p_kg").value||0,
        base:+p.querySelector(".p_base").value||0,
        vat:+p.querySelector(".p_vat").value||0,
        packaging:+p.querySelector(".p_pack").value||0,
        confezioni:+p.querySelector(".p_conf").value||0,
        is_collo:p.querySelector(".p_collo").checked
      }))
    }))
  }));
}

async function calculate(){
  const r = await fetch("/calculate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(collectData())});
  const j = await r.json();

  document.querySelector("#results tbody").innerHTML="";
  j.results.forEach(r=>{
    document.querySelector("#results tbody").innerHTML+=`<tr>${r.map(x=>`<td>${x}</td>`).join("")}</tr>`;
  });

  document.getElementById("summary").textContent = j.summaries.map(
    s=>`${s[0]} → Peso ${s[1].toFixed(2)} kg | Colli ${s[2]} | Quota €${s[3].toFixed(2)} | Incidenza €${s[4].toFixed(4)}/kg`
  ).join("\n");
}

async function makePDF(){
  const r = await fetch("/pdf",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(collectData())});
  const blob = await r.blob();
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob);
  a.download="calcolo.pdf";
  a.click();
}
