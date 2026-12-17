/* 趨勢頁「自己比一比」與預測頁篩選。純前端、不連外部。 */
(function(){
  const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>Array.from(r.querySelectorAll(s));
  // ---- compare
  const out=$('#ng-out');
  if(out && window.JH_STMTS){
    const B=window.JH_BUCKETS, S=window.JH_STMTS;
    const bi=y=>B.findIndex(b=>y>=b[1]&&y<=b[2]);
    const base=B.map(()=>0); S.forEach(s=>{const i=bi(s[0]); if(i>=0) base[i]++;});
    const COL=['#3d4f5f','#7a3e2c','#2f5d45','#8a5a16'];
    const esc=t=>t.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
    function run(q){
      const terms=q.split(/[,，、]/).map(t=>t.trim().toLowerCase()).filter(Boolean).slice(0,4);
      if(!terms.length){out.innerHTML='<p class="notes">請輸入詞。</p>';return;}
      const series=terms.map(t=>{const c=B.map(()=>0);let tot=0;S.forEach(s=>{if(s[1].includes(t)||s[2].includes(t)){const i=bi(s[0]);if(i>=0){c[i]++;tot++;}}});return {t,c,tot,v:c.map((n,i)=>base[i]?n/base[i]*100:0)};});
      const W=760,H=240,L=40,R=10,T=10,Bm=34, mx=Math.max(1,...series.flatMap(s=>s.v));
      const x=i=>L+i*(W-L-R)/(B.length-1), y=v=>T+(H-T-Bm)*(1-v/mx);
      let g=`<svg viewBox="0 0 ${W} ${H}" class="ng-svg" role="img" aria-label="逐期比例">`;
      for(let k=0;k<=4;k++){const v=mx*k/4;g+=`<line x1="${L}" x2="${W-R}" y1="${y(v)}" y2="${y(v)}" stroke="#e3ddd0"/><text x="${L-6}" y="${y(v)+4}" text-anchor="end" font-size="10" fill="#9a9588">${v.toFixed(1)}</text>`;}
      B.forEach((b,i)=>{g+=`<text x="${x(i)}" y="${H-Bm+16}" text-anchor="middle" font-size="10" fill="#6a665c">${b[0]}</text><text x="${x(i)}" y="${H-Bm+28}" text-anchor="middle" font-size="9" fill="#9a9588">n=${base[i]}</text>`;});
      series.forEach((s,j)=>{g+=`<polyline fill="none" stroke="${COL[j]}" stroke-width="2" points="${s.v.map((v,i)=>x(i)+','+y(v)).join(' ')}"/>`;s.v.forEach((v,i)=>{g+=`<circle cx="${x(i)}" cy="${y(v)}" r="3" fill="${COL[j]}"><title>${esc(s.t)} · ${B[i][0]}：${s.c[i]}/${base[i]} 句（${v.toFixed(1)}%）</title></circle>`;});});
      g+='</svg>';
      const leg=series.map((s,j)=>`<span><i style="background:${COL[j]}"></i>${esc(s.t)}（共 ${s.tot} 句）</span>`).join('');
      out.innerHTML=`<div class="stk-legend">${leg}</div>${g}<p class="notes">縱軸＝每 100 句原話中提到的句數；子字串比對（例如 robot 也會命中 robotics）。</p>`;
    }
    const f=$('.ng-form'), inp=$('#ngq');
    f.addEventListener('submit',()=>run(inp.value));
    $$('.ng-presets [data-ng]').forEach(b=>b.addEventListener('click',()=>{inp.value=b.dataset.ng;run(inp.value);}));
    const qs=new URLSearchParams(location.search).get('q'); inp.value=qs||'ai factory, data center'; run(inp.value);
  }
  // ---- predictions filter
  const list=$('#pred-list');
  if(list){
    const items=$$('article.pred',list), cnt=$('#f-count');
    const F={topic:$('#f-topic'),year:$('#f-year'),kind:$('#f-kind'),status:$('#f-status'),q:$('#f-q')};
    function ap(){
      const q=F.q.value.trim().toLowerCase(); let n=0;
      items.forEach(a=>{const d=a.dataset;let ok=(!F.topic.value||d.topic===F.topic.value)&&(!F.year.value||d.year===F.year.value)&&(!F.kind.value||d.kind===F.kind.value)&&(F.status.value!=='due'||d.due==='1')&&(F.status.value!=='cand'||d.cand==='1')&&(!q||a.textContent.toLowerCase().includes(q));a.hidden=!ok;if(ok)n++;});
      cnt.textContent=`顯示 ${n} / ${items.length} 筆`;
    }
    Object.values(F).forEach(el=>el.addEventListener('input',ap)); ap();
  }
})();
