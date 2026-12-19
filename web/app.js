"use strict";
const slider=document.getElementById("delta"), value=document.getElementById("value"), result=document.getElementById("result");
let generation=0;
async function read(url){const r=await fetch(url);if(!r.ok)throw new Error("Request failed: "+r.status);return r.json();}
async function update(){const id=++generation;value.textContent=slider.value;try{const d=await read("/api/scenario?ndvi_delta="+encodeURIComponent(slider.value));if(id===generation)result.textContent=JSON.stringify(d,null,2);}catch(e){if(id===generation)result.textContent=e.message;}}
read("/api/readings").then(rows=>document.getElementById("latest").textContent=JSON.stringify(rows.at(-1),null,2)).catch(e=>document.getElementById("latest").textContent=e.message);
slider.addEventListener("input",update);update();
