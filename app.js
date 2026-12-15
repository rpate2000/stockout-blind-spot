const $=id=>document.getElementById(id), fmt=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:1});
const defs=[['region','Region',['All',...DATA.regions],'Scope'],['family','Product family',['All',...DATA.families],'Scope'],['period','Evaluation window',['All 126 days','First 42 days','Middle 42 days','Last 42 days'],'Scope'],['severity','Censoring severity',['All',...DATA.severity],'Scope'],['method','Estimator',DATA.methods,'Scenario'],['interval','Interval multiplier',['1.28 × training SD','1.96 × training SD'],'Scenario']];
const tryText=(label, value)=>{const x=document.createElement(label);x.textContent=value;return x};
for(const [id,name,opts] of defs){const l=tryText('label',name),s=document.createElement('select');s.id=id;opts.forEach((v,i)=>{const o=tryText('option',v);o.value=i;s.append(o)});l.append(s);$('controls').append(l);s.onchange=()=>render(id)}
const tools=document.createElement('div');tools.className='tools';for(const [id,label,listener] of [['reset','Reset',()=>{defs.forEach(([k])=>$(k).value='0');render('reset')}],['csv','Export daily CSV',exportCSV]]){const b=tryText('button',label);b.id=id;b.onclick=listener;tools.append(b)}$('controls').append(tools);
let prev,current=[];
function compute(){
 const [reg,fam,p,sev,model,z]=defs.map(([k])=>+$(k).value);
 const daily=new Map();
 for(const [r,c,d,b,n,s,t,exact,values] of DATA.rows){
  if((reg&&r!==reg-1)||(fam&&c!==fam-1)||(p&&Math.floor((d-43)/42)!==p-1)||(sev&&b!==sev-1))continue;
  const arr=daily.get(d)||[d,0,0,0,0,0,0,0,0,0]; const v=values[model];
  [n,s,v[0],t,v[5+z],v[7+z],v[1],v[3+z],exact].forEach((x,i)=>arr[i+1]+=x);daily.set(d,arr)
 }
 return [...daily.values()].sort((a,b)=>a[0]-b[0]);
}
function render(cause){
 current=compute();
 const tot=i=>current.reduce((n,r)=>n+r[i],0), n=tot(1);
 const metrics=[['At-cap facts',n,'rows'],['Estimated missed demand',tot(3)-tot(2),'units'],['Simulated missed demand',tot(4)-tot(2),'units'],['Holdout mean absolute error',n?tot(7)/n:null,'units per row'],['Measured interval coverage',n?100*tot(8)/n:null,'%']];
 const def=defs.find(d=>d[0]===cause);
 $('change').textContent=def?def[3]+' change · '+def[1]+': '+$(def[0]).selectedOptions[0].textContent+(n?'':' · Empty scope'):cause==='reset'?'Reset to baseline · compared with the prior view.':'Baseline · all held-out at-cap rows; estimate compared with synthetic truth.';
 $('metrics').replaceChildren(...metrics.map(([k,x,unit],i)=>{const f=v=>v===null?'Unavailable':fmt(v)+(unit==='%'?'%':' '+unit); const old=prev?.[i]?.[1];return tryText('li',k+': '+(prev?old===x?f(x)+' (unchanged)':f(old)+' → '+f(x):f(x)))}));
 prev=metrics;
 $('rows').replaceChildren(...current.map(r=>{const tr=document.createElement('tr');tr.append(...r.slice(0,7).map(v=>tryText('td',fmt(v))));return tr}));
 const W=780,H=272,L=73,R=22,top=16,bt=236,max=Math.max(1,...current.map(a=>Math.max(a[4],a[6])));
 const X=i=>L+i*(W-L-R)/Math.max(1,current.length-1),Y=v=>bt-(bt-top)*v/max,P=j=>current.map((r,i)=>X(i).toFixed(1)+','+Y(r[j]).toFixed(1));
 const grid=[0,.25,.5,.75,1].map(f=>'<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(f*max)+'" y2="'+Y(f*max)+'" stroke="#d7e4eb"/><text x="6" y="'+(Y(f*max)+5)+'">'+fmt(f*max)+'</text>').join('');
 const poly=(j,stroke,dash='')=>'<polyline fill="none" stroke="'+stroke+'" stroke-width="2.5" stroke-dasharray="'+dash+'" points="'+P(j).join(' ')+'"/>';
 $('trace').innerHTML=n?'<svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Daily units of recorded sales, modeled and simulated demand, with prediction limits"><g font-size="14" fill="#153247">'+grid+'<text x="'+L+'" y="260">Day '+current[0][0]+'</text><text text-anchor="end" x="'+(W-R)+'" y="260">Day '+current.at(-1)[0]+'</text></g><polygon fill="#ded3ec" points="'+P(6).concat(P(5).reverse()).join(' ')+'"/>'+poly(4,'#2e2735','6 4')+poly(3,'#185873')+poly(2,'#a53c32')+'</svg>':'<p>No at-cap observations match this scope.</p>';
 $('caption').textContent=n?fmt(tot(9))+' of '+fmt(n)+' at-cap rows had no true missed units in the synthetic holdout. Exact daily values are below.':'No model metrics or interval coverage are available.';
}
function exportCSV(){const result=['day,at_cap_rows,sales_units,estimated_demand_units,simulated_demand_units,lower_units,upper_units,absolute_error_units,interval_hits,exact_sellthrough_rows',...current.map(r=>r.join(','))].join('\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([result],{type:'text/csv'}));a.download='stockout-audit.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
render();
