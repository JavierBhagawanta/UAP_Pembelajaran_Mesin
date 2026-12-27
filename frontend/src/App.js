import React, { useEffect, useRef, useState } from 'react';
import experiment from './experiment.json';
import validatorSummary from './validator_summary.json';

const h = React.createElement;
const { classes, models, audit, config, training } = experiment;
const fmt = (n) => Number(n).toLocaleString('id-ID');
const pct = (n) => Number(n * 100).toLocaleString('id-ID', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + '%';
const decimal = (n, digits = 2) => Number(n).toLocaleString('id-ID', { maximumFractionDigits: digits });
const pages = [
  ['beranda', 'Beranda'], ['prediksi', 'Klasifikasi'], ['evaluasi', 'Evaluasi'],
  ['dataset', 'Dataset'], ['metode', 'Metode'],
];
const metrics = [['accuracy', 'Accuracy'], ['precision', 'Precision macro'], ['recall', 'Recall macro'], ['f1', 'Macro-F1']];
const modelColor = (i) => i === 0 ? 'scratch' : 'transfer';
const clsName = (key) => classes.find(c => c.key === key)?.name || key;
const stageName = {cnn_scratch:'CNN Scratch',mobilenet_head:'MobileNetV2 · head',mobilenet_finetune:'MobileNetV2 · fine-tuning'};

function LinkButton({to, children, variant='primary'}) {
  return h('a', {href:'#'+to, className:'button '+variant}, children, h('span', {className:'arrow', 'aria-hidden':true}, '↗'));
}
const navIcons = {
  beranda:'▦', prediksi:'◎', evaluasi:'▥', dataset:'▤', metode:'↳'
};
function Header({page,compact,onToggle}) {
  return h('aside',{className:'sidebar'},
    h('a',{href:'#beranda',className:'brand','aria-label':'SayurVision — beranda'},
      h('span',{className:'brand-symbol','aria-hidden':true},h('i'),h('i'),h('i')),
      h('span',{className:'brand-text'},'sayur',h('b',null,'vision'),h('span',{className:'brand-dot'},'.'))
    ),
    h('nav',{'aria-label':'Navigasi utama'},
      ...pages.map(([id,name])=>h('a',{key:id,href:'#'+id,title:name,className:page===id?'active':'','aria-current':page===id?'page':undefined},
        h('span',{className:'nav-icon','aria-hidden':true},navIcons[id]),h('span',null,name)))
    ),
    h('a',{className:'sidebar-dataset',href:'https://www.kaggle.com/datasets/misrakahmed/vegetable-image-dataset',target:'_blank',rel:'noreferrer',title:'Buka sumber dataset di Kaggle'},h('span',{'aria-hidden':true},'↗'),h('span',null,'Sumber dataset',h('small',null,'Vegetable Image Dataset'))),
    h('button',{type:'button',className:'sidebar-toggle',onClick:onToggle,'aria-label':compact?'Perluas sidebar':'Ringkas sidebar','aria-expanded':!compact},compact?'→':'←',h('span',null,'Ringkas navigasi')),
    h('div',{className:'sidebar-bottom'},
      h('div',{className:'identity'},h('div',{className:'avatar','aria-hidden':true},'JB'),
        h('div',null,h('strong',null,'Javier Bhagawanta'),h('small',null,'202310370311314'))),
      h('div',{className:'sidebar-course'},'UAP Pembelajaran Mesin · 2026')
    )
  );
}
function Footer() {
  return h('footer',{className:'footer'},h('span',null,'SayurVision / Universitas Muhammadiyah Malang'),h('span',null,'UAP Pembelajaran Mesin · 2026'));
}
function PageTitle({title, description, action}) {
  return h('div',{className:'page-title'},h('div',null,h('h1',null,title),h('p',null,description)),action);
}
function Specimen({item, featured=false}) {
  return h('figure',{className:'specimen'+(featured?' featured':'')},
    h('img',{src:item.photo,alt:'Contoh foto training '+item.name,draggable:false}),
    h('figcaption',null,h('strong',null,item.name),h('span',null,item.key))
  );
}
function StatRail() {
  const items = [
    [fmt(audit.clean_images),'Citra bersih','Setelah audit duplikat','dataset','▤'],
    [fmt(classes.length),'Kelas target','Jenis sayuran','dataset','◎'],
    [pct(models[0].accuracy),'CNN Scratch','Accuracy · test set','evaluasi','▥'],
    [pct(models[1].accuracy),'MobileNetV2','Accuracy · test set','evaluasi','▥']
  ];
  return h('div',{className:'stat-rail'},...items.map(([value,label,detail,to,icon],i)=>
    h('a',{href:'#'+to,className:'stat dashboard-card stat-'+i,key:label},
      h('div',{className:'stat-header'},h('span',null,label),h('span',{className:'stat-icon','aria-hidden':true},icon)),
      h('strong',null,value),h('small',null,detail,h('span',{'aria-hidden':true},' ↗')))));
}
function HomeChart() {
  const [metric,setMetric]=useState('accuracy');
  const label = metrics.find(([key])=>key===metric)[1];
  return h('article',{className:'dashboard-card model-chart'},
    h('div',{className:'dashboard-heading'},
      h('div',null,h('h2',null,'Performa model'),h('p',null,'1.000 citra uji yang sama')),
      h('label',{className:'chart-select'},h('span',{className:'sr-only'},'Pilih metrik'),h('select',{value:metric,onChange:e=>setMetric(e.target.value),'aria-label':'Metrik perbandingan'},...metrics.map(([key,name])=>h('option',{key,value:key},name))))
    ),
    h('div',{className:'chart-metric-summary'},h('strong',null,pct(models[1][metric])),h('span',null,label+' · MobileNetV2'),h('span',{className:'metric-delta'},'+'+decimal((models[1][metric]-models[0][metric])*100)+' pp vs CNN')),
    h('div',{className:'chart-content'},
      h('div',{className:'chart-axis','aria-hidden':true},...[100,75,50,25,0].map(v=>h('span',{key:v},v+'%'))),
      h('div',{className:'chart-plot','aria-label':label+' pada test set'},
        h('div',{className:'chart-gridlines','aria-hidden':true},...[100,75,50,25,0].map(v=>h('i',{key:v}))),
        h('div',{className:'chart-columns'},...models.map((m,i)=>
          h('div',{className:'chart-column',key:m.key},
            h('div',{className:'chart-column-track'},
              h('div',{className:'chart-column-fill '+modelColor(i),style:{height:(m[metric]*100)+'%'},tabIndex:0,role:'img',title:m.name+' · '+label+': '+pct(m[metric]),'aria-label':m.name+' '+label+' '+pct(m[metric])},
                h('span',{className:'chart-value'},pct(m[metric])),h('span',{className:'bar-tooltip'},m.name+' · '+pct(m[metric])))),
            h('span',{className:'chart-model-name'},h('i',{className:'model-dot '+modelColor(i)}),m.name)
          )))
      )
    ),
    h('div',{className:'dashboard-chart-footer'},h('p',null,'Skala 0–100%. Nilai dari test set penelitian, bukan jaminan akurasi foto baru.'),h('a',{className:'text-link',href:'#evaluasi'},'Evaluasi lengkap →'))
  );
}
function DatasetChart() {
  const split=Object.entries(audit.split_counts);
  const colors=['#a7cd8c','#6c8e7a','#cfa37a'];
  const share=split[0][1]/audit.clean_images*100, second=share+split[1][1]/audit.clean_images*100;
  return h('article',{className:'dashboard-card dataset-chart'},
    h('div',{className:'dashboard-heading'},h('div',null,h('h2',null,'Pembagian dataset'),h('p',null,'Train, validation, test')),h('a',{href:'#dataset',className:'small-link','aria-label':'Lihat detail dataset'},'↗')),
    h('div',{className:'donut',title:'Train 4.999 · Validation 1.000 · Test 1.000',role:'img','aria-label':split.map(([k,v])=>k+' '+fmt(v)).join(', '),style:{background:'conic-gradient('+colors[0]+' 0 '+share+'%, '+colors[1]+' '+share+'% '+second+'%, '+colors[2]+' '+second+'% 100%)'}},
      h('div',{className:'donut-center'},h('strong',null,fmt(audit.clean_images)),h('span',null,'citra bersih'))),
    h('p',{className:'dataset-balance'},'Test seimbang · 200 citra per kelas'),
    h('div',{className:'donut-legend'},...split.map(([name,n],i)=>h('div',{key:name},h('span',null,h('i',{style:{background:colors[i]}}),name[0].toUpperCase()+name.slice(1)),h('strong',null,fmt(n)),h('small',null,decimal(n/audit.clean_images*100,1)+'%'))))
  );
}
function ClassExplorer() {
  const [selected,setSelected]=useState('Broccoli');
  const current=classes.find(c=>c.key===selected);
  return h('section',{className:'class-explorer','aria-label':'Jelajahi lima kelas sayuran'},
    h('div',{className:'class-portrait'},h('img',{src:current.photo,alt:'Contoh training '+current.name,key:current.key})),
    h('div',{className:'class-detail'},
      h('span',{className:'eyebrow'},'Jelajahi kelas'),
      h('h2',null,current.name),h('span',{className:'class-english'},current.key),
      h('div',{className:'class-count'},h('strong',null,fmt(current.train+current.validation+current.test)),h('span',null,'citra dalam dataset')),
      h('div',{className:'class-picker'},...classes.map(c=>h('button',{key:c.key,type:'button',title:c.name,'aria-label':'Lihat kelas '+c.name,'aria-pressed':selected===c.key,onClick:()=>setSelected(c.key),className:selected===c.key?'chosen':''},h('img',{src:c.photo,alt:''})))),
      h('a',{className:'text-link',href:'#dataset'},'Detail dataset →')
    )
  );
}
function Home() {
  const challenge=validatorSummary.challenge.find(r=>r.source==='vegetable_unseen');
  return h(React.Fragment,null,
    h('div',{className:'overview-hero'},
      h('section',{className:'overview-intro'},
        h('span',{className:'eyebrow'},'Analisis citra sayuran'),
        h('h1',null,'Lima sayuran.',h('span',null,'Dua sudut pandang.')),
        h('p',null,'Bandingkan CNN Scratch dan MobileNetV2, lalu telusuri bagian foto yang berkontribusi pada prediksi.'),
        h('div',{className:'overview-actions'},h(LinkButton,{to:'prediksi'},'Klasifikasikan foto'),h('a',{href:'#metode',className:'text-link'},'Pelajari metode →'))
      ),h(ClassExplorer)
    ),
    h(StatRail),
    h('div',{className:'dashboard-grid'},h(HomeChart),h(DatasetChart)),
    h('section',{className:'gate-overview'},
      h('div',{className:'gate-overview-intro'},h('span',{className:'gate-overview-icon','aria-hidden':true},'◎'),h('div',null,h('h2',null,'Penyaring input'),h('p',null,'Dapat salah menerima foto asing atau menolak foto valid.'))),
      h('div',{className:'gate-overview-value'},h('strong',null,pct(validatorSummary.threshold)),h('small',null,'Ambang demo lokal')),
      h('div',{className:'gate-overview-value'},h('strong',null,pct(challenge.rate)),h('small',null,'Penolakan sayuran challenge')),
      h('a',{href:'#evaluasi',className:'small-link',title:'Buka halaman evaluasi','aria-label':'Buka halaman evaluasi'},'↗')
    ),
    h('p',{className:'overview-caption'},'Metrik berasal dari test set penelitian. Confidence foto baru dan accuracy test memiliki arti yang berbeda.')
  );
}
function ProbabilityRows({result}) {
  return h('div',{className:'probability-rows'},...result.probabilities.map(p=>
    h('div',{className:'prob-row',key:p.label},
      h('div',{className:'prob-label'},h('span',null,p.name),h('strong',null,pct(p.value))),
      h('div',{className:'prob-track','aria-label':p.name+' '+pct(p.value)},
        h('div',{className:p.label===result.label?'winner':'',style:{width:Math.max(0,Math.min(100,p.value*100))+'%'}}))
    )));
}
function ResultCard({result, index, heat}) {
  return h('article',{className:'result-card '+modelColor(index)},
    h('header',{className:'result-heading'},h('div',{className:'model-dotline'},h('span',{className:'model-dot '+modelColor(index)}),result.name)),
    h('div',{className:'result-image'},h('img',{src:heat?result.gradcam:result.input,alt:(heat?'Grad-CAM ':'Input model ')+result.name}),h('span',null,heat?'Grad-CAM':'RGB 160 × 160')),
    h('div',{className:'result-body'},
      h('div',{className:'prediction-name'},h('div',null,h('small',null,'Prediksi'),h('strong',null,result.labelId)),h('div',null,h('small',null,'Confidence'),h('b',null,pct(result.confidence)))),
      h(ProbabilityRows,{result}),
      heat&&!result.heatNonzero&&h('p',{className:'small-message'},'Tidak ada kontribusi positif pada heatmap ini.')
    )
  );
}
function GateStatus({validation}) {
  const accepted = validation.accepted;
  const title = accepted?'Foto lolos penyaringan':'Foto tidak lolos validasi';
  return h('article',{className:'gate-status '+(accepted?'gate-accepted':'gate-rejected'),role:accepted?'status':'alert'},
    h('div',{className:'gate-status-main'},h('span',{className:'gate-mark','aria-hidden':true},accepted?'✓':'×'),
      h('div',null,h('h2',null,title),h('p',null,accepted?
        'Klasifikasi kedua model dijalankan. Penyaring tidak menjamin jenis sayuran sudah benar.':
        'Skor valid di bawah ambang. CNN Scratch dan MobileNetV2 tidak dijalankan; coba foto yang jelas dari salah satu lima kelas.'))),
    h('div',{className:'gate-numbers'},h('div',null,h('small',null,'Skor valid'),h('strong',null,pct(validation.score))),
       h('div',null,h('small',null,'Ambang penerimaan'),h('strong',null,pct(validation.threshold)))),
    h('div',{className:'gate-track','aria-hidden':true},
      h('div',{className:'gate-fill',style:{width:(validation.score*100)+'%'}}),
      h('i',{style:{left:(validation.threshold*100)+'%'}})),
    h('p',{className:'gate-caption'},'Skor penyaring bukan confidence klasifikasi. Angka tampilan dibulatkan.')
  );
}
function Predict() {
  const [file,setFile] = useState(null), [preview,setPreview] = useState(null);
  const [results,setResults] = useState(null), [error,setError] = useState('');
  const [validation,setValidation] = useState(null);
  const [busy,setBusy] = useState(false), [sampleBusy,setSampleBusy] = useState(false);
  const [activeSample,setActiveSample] = useState(null), [heat,setHeat] = useState(true), [dragging,setDragging] = useState(false);
  const inputRef=useRef(null), requestRef=useRef(null), generation=useRef(0), mounted=useRef(true);
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false; generation.current++;requestRef.current?.abort();}},[]);
  useEffect(()=>{
    if(!file){setPreview(null);return;}
    const url=URL.createObjectURL(file);
    setPreview(url);
    return ()=>URL.revokeObjectURL(url);
  },[file]);
  function resetRequest(){
    generation.current++;
    requestRef.current?.abort();
    setResults(null);setValidation(null);setBusy(false);setSampleBusy(false);setError('');
  }
  function choose(candidate, sample=null){
    resetRequest();
    setFile(null);setActiveSample(null);
    if(!candidate)return;
    if(candidate.size>10*1024*1024){setError('Ukuran foto maksimum 10 MB.');return;}
    if(!/\.(jpe?g|png|webp)$/i.test(candidate.name)&&!['image/jpeg','image/png','image/webp'].includes(candidate.type)){
      setError('Gunakan foto JPEG, PNG, atau WEBP.');return;
    }
    setFile(candidate);setActiveSample(sample);
  }
  async function useSample(c){
    resetRequest();setFile(null);setActiveSample(null);setSampleBusy(true);
    const token=generation.current;
    try {
      const response=await fetch(c.photo);
      if(!response.ok)throw Error('Contoh gambar tidak tersedia.');
      const blob=await response.blob();
      if(mounted.current&&token===generation.current)choose(new File([blob],c.key+'-contoh.webp',{type:'image/webp'}),c.key);
    }catch(e){
      if(mounted.current&&token===generation.current){setSampleBusy(false);setError(e.message);}
    }
  }
  async function run(){
    if(!file||busy||sampleBusy)return;
    resetRequest();setBusy(true);
    const token=generation.current, controller=new AbortController();
    requestRef.current=controller;
    try{
      const form=new FormData();form.append('image',file);
      const response=await fetch('/api/predict',{method:'POST',body:form,signal:controller.signal});
      let data;
      try{data=await response.json();}catch{throw Error('Server Flask belum merespons. Pastikan terminal backend berjalan di port 8000.');}
      if(!response.ok)throw Error(data.error||'Prediksi gagal.');
      const v=data.validation;
      if(!v||typeof v.accepted!=='boolean'||![v.score,v.threshold].every(n=>Number.isFinite(n)&&n>=0&&n<=1)||
        v.accepted!==(v.score>=v.threshold)||!Array.isArray(data.models)||data.models.length!==(v.accepted?2:0)){
        throw Error('Respons validator tidak lengkap. Pastikan backend Flask sudah memakai revisi validator.');
      }
      if(mounted.current&&token===generation.current){setValidation(v);setResults(v.accepted?data.models:null);setHeat(true);}
    }catch(e){
      if(mounted.current&&token===generation.current&&e.name!=='AbortError')setError(e.message==='Failed to fetch'?'Tidak dapat terhubung ke Flask. Periksa terminal backend.':e.message);
    }finally{
      if(mounted.current&&token===generation.current){setBusy(false);requestRef.current=null;}
    }
  }
  return h(React.Fragment,null,
    h(PageTitle,{title:'Klasifikasi sayuran',description:'Foto diperiksa oleh penyaring input sebelum dibandingkan oleh CNN Scratch dan MobileNetV2.'}),
    h('div',{className:'prediction-layout'},
      h('section',{className:'upload-panel panel'},
        h('div',{className:'panel-heading'},h('h2',null,'Foto masukan'),h('span',{className:'muted'},'Maks. 10 MB')),
        h('input',{ref:inputRef,type:'file',accept:'image/jpeg,image/png,image/webp',className:'sr-only','aria-label':'Pilih foto sayuran',onChange:e=>{choose(e.target.files[0]);e.target.value='';}}),
        h('div',{className:'dropzone'+(dragging?' dragging':''),onDragOver:e=>{e.preventDefault();setDragging(true);},onDragLeave:()=>setDragging(false),onDrop:e=>{e.preventDefault();setDragging(false);choose(e.dataTransfer.files[0]);}},
          preview?h('div',{className:'uploaded-preview'},h('img',{src:preview,alt:'Foto yang akan diklasifikasikan'})):
            h('button',{type:'button',className:'drop-button',onClick:()=>inputRef.current.click()},h('span',{className:'upload-symbol','aria-hidden':true},'↑'),h('strong',null,'Pilih atau jatuhkan foto'),h('span',null,'JPG, PNG, WEBP')),
          file&&h('div',{className:'file-line'},h('span',null,file.name),h('button',{className:'text-button',type:'button',onClick:()=>choose(null)},'Hapus'))
        ),
        file&&h('button',{type:'button',className:'button outline full',onClick:()=>inputRef.current.click()},'Ganti foto'),
        h('div',{className:'sample-label'},h('span',null,'Atau gunakan contoh training'),sampleBusy&&h('span',{role:'status'},'Memuat…')),
        h('div',{className:'sample-row'},...classes.map(c=>h('button',{type:'button',className:'sample'+(activeSample===c.key?' selected':''),key:c.key,onClick:()=>useSample(c),'aria-label':'Pilih contoh '+c.name,'aria-pressed':activeSample===c.key},h('img',{src:c.photo,alt:c.name}),h('span',null,c.name)))),
        h('button',{type:'button',className:'button primary full predict-action',disabled:!file||busy||sampleBusy,onClick:run},busy?'Memeriksa foto…':'Validasi & prediksi',h('span',{className:'arrow','aria-hidden':true},'→')),
        h('p',{className:'muted upload-note'},'Prediksi dilakukan tanpa training ulang. Foto tidak disimpan sebagai dataset.')
      ),
      h('section',{className:'prediction-results','aria-live':'polite','aria-busy':busy},
        error&&h('div',{className:'error-message',role:'alert'},error),
        busy&&h('div',{className:'loading-panel',role:'status'},h('div',{className:'spinner'}),h('h3',null,'Memeriksa foto'),h('p',null,'Jika foto lolos penyaringan, kedua model menghitung prediksi dan Grad-CAM.')),
        !results&&!validation&&!busy&&!error&&h('div',{className:'empty-results'},h('span',{className:'empty-mark','aria-hidden':true},'⇄'),h('h2',null,'Hasil kedua model'),h('p',null,'Pilih foto, lalu klik Validasi & prediksi. Jika lolos penyaringan, probabilitas dan Grad-CAM akan ditampilkan.'),h('div',{className:'waiting-models'},...models.map((m,i)=>h('span',{key:m.name},h('i',{className:'model-dot '+modelColor(i)}),m.name)))),
        validation&&!busy&&h(GateStatus,{validation}),
        results&&h(React.Fragment,null,
          h('div',{className:'results-top'},h('div',null,h('p',{className:'result-context'},'Perbandingan model · input yang sama'),h('h2',null,results[0].label===results[1].label?'Kedua model sepakat: '+results[0].labelId:'Kedua model memprediksi kelas berbeda')),
          h('div',{className:'segmented','aria-label':'Tampilan visual'},h('button',{type:'button',className:!heat?'is-selected':'',onClick:()=>setHeat(false),'aria-pressed':!heat},'Input'),h('button',{type:'button',className:heat?'is-selected':'',onClick:()=>setHeat(true),'aria-pressed':heat},'Grad-CAM'))),
          h('div',{className:'result-grid'},...results.map((r,i)=>h(ResultCard,{key:r.name,result:r,index:i,heat}))),
          h('div',{className:'scope-note result-note'},h('strong',null,'Cara membaca Grad-CAM'),h('span',null,'Warna hangat menunjukkan kontribusi positif relatif terhadap logit kelas prediksi. Bukan segmentasi maupun bukti kausal.'))
        )
      )
    ),
    h('div',{className:'scope-note'},h('strong',null,'Perlu diperhatikan'),h('span',null,'Confidence bukan accuracy test. Penyaring masih bisa salah menerima foto asing atau menolak foto valid. Gunakan satu sayuran yang jelas.'))
  );
}
function MetricComparison(){
  return h('div',{className:'compare-metrics panel'},h('div',{className:'panel-heading'},h('h2',null,'Perbandingan metrik'),h('span',{className:'muted'},'Skala 0–100%')),
    h('div',{className:'chart-legend'},...models.map((m,i)=>h('span',{key:m.name},h('i',{className:'model-dot '+modelColor(i)}),m.name))),
    ...metrics.map(([key,label])=>h('div',{className:'compare-row',key},h('strong',null,label),h('div',{className:'bar-pair'},...models.map((m,i)=>h('div',{className:'compare-bar',key:m.name},h('div',{className:'compare-track'},h('div',{className:modelColor(i),style:{width:(m[key]*100)+'%'}})),h('span',null,pct(m[key]))))))));
}
function Matrix({model,index}){
  return h('article',{className:'panel matrix-card'},h('div',{className:'model-dotline'},h('i',{className:'model-dot '+modelColor(index)}),model.name),
    h('p',{className:'muted'},'Aktual ↓ / Prediksi →'),
    h('div',{className:'table-scroll'},h('table',{className:'matrix'},h('thead',null,h('tr',null,h('th',null,''),...classes.map(c=>h('th',{key:c.key,scope:'col'},c.name)))),
      h('tbody',null,...model.matrix.map((row,i)=>h('tr',{key:classes[i].key},h('th',{scope:'row'},classes[i].name),...row.map((v,j)=>h('td',{key:j,className:i===j?'diagonal':v?'wrong':'zero',style:{background:i===j?'rgba(44,102,70,'+(.18+.69*v/200)+')':v?'#593721':undefined,color:i===j&&v>100?'#fff':v&&i!==j?'#ffdab7':undefined}},v))))))));
}
function DataTable({headers,rows,className=''}) {
  return h('div',{className:'table-scroll'},h('table',{className:'data-table '+className},h('thead',null,h('tr',null,...headers.map((v,i)=>h('th',{key:i,scope:'col'},v)))),
    h('tbody',null,...rows.map((r,i)=>h('tr',{key:i},...r.map((v,j)=>j===0?h('th',{key:j,scope:'row'},v):h('td',{key:j},v)))))));
}
function ValidatorEvaluation(){
  const v=validatorSummary;
  const label={vegetable_valid:'Sayuran target',vegetable_known:'Sayuran lain (dikenal)',cifar_known:'CIFAR-100 (dikenal)',vegetable_unseen:'Sayuran asing (challenge)',cifar_unseen:'CIFAR-100 (challenge)'};
  const rows=[...v.test,...v.challenge].map(r=>[label[r.source],fmt(r.samples),fmt(r.accepted),fmt(r.rejected),pct(r.rate)]);
  return h(React.Fragment,null,
    h('article',{className:'panel gate-evaluation'},
      h('div',{className:'panel-heading'},h('div',null,h('h2',null,'Evaluasi penyaring input'),h('p',{className:'muted'},'Eksperimen tambahan; bukan model pembanding ketiga.')),h('a',{className:'button outline',href:'/figures/evaluasi_validator.csv',download:true},'Unduh CSV ↓')),
      h('div',{className:'gate-eval-stats'},h('div',null,h('strong',null,pct(v.testAccuracy)),h('span',null,'Accuracy gate · '+fmt(v.testSamples)+' test')),h('div',null,h('strong',null,pct(v.threshold)),h('span',null,'Ambang · uji lokal')),h('div',null,h('strong',null,decimal(v.size)+' MiB'),h('span',null,'Ukuran model tambahan'))),
      h(DataTable,{headers:['Kelompok','Citra','Diterima','Ditolak','Keputusan benar'],rows}),
      h('p',{className:'muted'},'Keputusan benar berarti target diterima atau non-target ditolak. Skor V1 dihitung ulang pada ambang 50%, tanpa training ulang. Kategori challenge tidak digunakan saat training maupun validation.'),
      h('h3',null,'Perbandingan ambang awal dan 50%'),
      h(DataTable,{headers:['Kelompok','Awal 99,31%','Uji lokal 50%'],rows:v.comparison.filter(r=>r.split!=='validation').map(r=>[label[r.source],pct(r.rate_original),pct(r.rate_threshold50)])}),
      h('p',{className:'muted'},'Pada 50%, kriteria review awal penolakan sayuran challenge (minimal 80%) tidak terpenuhi. Penolakan non-target tidak dijamin.'),
      h('h3',null,'Sayuran asing per kategori'),
      h(DataTable,{headers:['Kategori','Citra','Lolos (salah)','Ditolak (benar)','Tingkat penolakan'],rows:v.unseenVegetables.map(r=>[r.category,fmt(r.samples),fmt(r.accepted),fmt(r.rejected),pct(r.rate)])})
    ),
    h('div',{className:'matrix-grid gate-figures'},
      h('article',{className:'panel figure-panel'},h('h2',null,'Confusion matrix penyaring'),h('img',{src:'/figures/confusion_matrix_validator.png',alt:'Confusion matrix test valid dan invalid'})),
      h('article',{className:'panel figure-panel'},h('h2',null,'Distribusi skor'),h('img',{src:'/figures/distribusi_skor_validator.png',alt:'Distribusi skor valid pada test dengan threshold'}))
    ),
    h('div',{className:'scope-note'},h('strong',null,'Batasan penyaring'),h('span',null,'Ambang 50% adalah penyesuaian manual untuk demo, bukan kalibrasi independen. Uji manual awal: 6/6 citra target diterima dan 4/4 foto non-sayuran ditolak; satu foto cabai lolos. Putaran lanjutan: 6/8 foto target diterima dan 5/7 foto non-target ditolak (satu cabai dan satu motor lolos). Ini pengamatan terbatas, bukan estimasi akurasi populasi. CIFAR-100 beresolusi rendah; penolakan semua objek asing tidak dijamin.'))
  );
}
function Evaluation() {
  const [tab,setTab]=useState('summary'),[reportModel,setReportModel]=useState(0);
  const tabs=[['summary','Ringkasan'],['matrix','Confusion matrix'],['report','Per kelas'],['training','Riwayat training'],['gradcam','Grad-CAM'],['validator','Validasi input']];
  return h(React.Fragment,null,
    h(PageTitle,{title:'Evaluasi model',description:'Hasil test set: 1.000 citra, 200 citra setiap kelas.',action:h('a',{href:'/figures/hasil_evaluasi.csv',download:'hasil_evaluasi.csv',className:'button outline'},'Unduh CSV ↓')}),
    h('div',{className:'score-pair'},...models.map((m,i)=>h('article',{className:'score-card '+modelColor(i),key:m.name},
      h('div',{className:'model-dotline'},h('i',{className:'model-dot '+modelColor(i)}),m.name),
      h('div',{className:'score-main'},h('strong',null,pct(m.accuracy)),h('div',null,'Test accuracy',h('small',null,fmt(Math.round(m.accuracy*m.testSamples))+' dari '+fmt(m.testSamples)+' benar'))),
      h('div',{className:'score-details'},h('span',null,'Macro-F1 ',h('b',null,pct(m.f1))),h('span',null,'Ukuran ',h('b',null,decimal(m.size)+' MiB')))))),
    h('div',{className:'tabbar','aria-label':'Bagian evaluasi'},...tabs.map(([id,name])=>h('button',{key:id,type:'button',onClick:()=>setTab(id),className:tab===id?'current':'','aria-pressed':tab===id},name))),
    tab==='summary'&&h('div',{className:'evaluation-grid'},h(MetricComparison),h('article',{className:'panel evaluation-insight'},h('h2',null,'Hasil eksperimen'),h('div',{className:'insight-big'},'+'+decimal((models[1].f1-models[0].f1)*100)+' pp'),h('p',null,'Peningkatan Macro-F1 MobileNetV2 dibanding CNN Scratch pada test set yang sama.'),h('hr'),h('strong',null,'Efisiensi model'),h('p',null,'CNN Scratch lebih ringan: '+fmt(models[0].parameters)+' parameter dibanding '+fmt(models[1].parameters)+' pada MobileNetV2.'),h('p',{className:'muted'},'Accuracy 100% hanya berlaku pada test set penelitian ini.'))),
    tab==='matrix'&&h(React.Fragment,null,h('div',{className:'matrix-grid'},...models.map((m,i)=>h(Matrix,{model:m,index:i,key:m.name}))),h('div',{className:'scope-note'},h('strong',null,'Interpretasi'),h('span',null,'Diagonal adalah prediksi benar. CNN salah 10 gambar; kesalahan terbanyak tomat → mentimun (5). MobileNetV2 benar pada seluruh 1.000 gambar uji.'))),
    tab==='report'&&h('article',{className:'panel'},h('div',{className:'panel-heading'},h('h2',null,'Classification report'),h('label',{className:'select-wrap'},'Model ',h('select',{value:reportModel,onChange:e=>setReportModel(Number(e.target.value))},...models.map((m,i)=>h('option',{key:m.name,value:i},m.name))))),
      h(DataTable,{headers:['Kelas','Precision','Recall','F1-score','Support'],rows:models[reportModel].report.map(r=>[clsName(r.label),pct(r.precision),pct(r.recall),pct(r['f1-score']),fmt(r.support)])})),
    tab==='training'&&h('article',{className:'panel figure-panel'},h('h2',null,'Accuracy dan loss selama training'),h('img',{src:'/figures/grafik_training.png',alt:'Grafik accuracy dan loss training serta validation'}),h(DataTable,{headers:['Tahap','Epoch dijalankan','Epoch terbaik','Val loss terbaik','Val accuracy'],rows:training.map(r=>[stageName[r.stage],r.epochs_run,r.best_epoch,Number(r.best_val_loss).toPrecision(4),pct(Number(r.val_accuracy_at_best_loss))])})),
    tab==='gradcam'&&h('article',{className:'panel figure-panel'},h('h2',null,'Grad-CAM pada sampel test'),h('p',{className:'muted'},'Dua model memproses sampel test yang sama. Warna hangat menunjukkan kontribusi positif relatif.'),h('img',{src:'/figures/gradcam_perbandingan.png',alt:'Perbandingan Grad-CAM pada lima kelas sayuran dari test set'})),
    tab==='validator'&&h(ValidatorEvaluation),
    h('div',{className:'scope-note'},h('strong',null,'Batasan evaluasi'),h('span',null,'Satu seed, belum diuji pada data eksternal, dan audit duplikat tidak mencakup seluruh citra hampir identik.'))
  );
}
function Dataset(){
  const totals=classes.reduce((a,c)=>({train:a.train+c.train,validation:a.validation+c.validation,test:a.test+c.test}),{train:0,validation:0,test:0});
  const rows=classes.map(c=>[c.name,fmt(c.train),fmt(c.validation),fmt(c.test),fmt(c.train+c.validation+c.test)]);
  rows.push(['Total',fmt(totals.train),fmt(totals.validation),fmt(totals.test),fmt(audit.clean_images)]);
  return h(React.Fragment,null,
    h(PageTitle,{title:'Dataset & audit',description:'Vegetable Image Dataset. Lima dari 15 kategori dipilih untuk eksperimen.',action:h('a',{href:'https://www.kaggle.com/datasets/misrakahmed/vegetable-image-dataset',target:'_blank',rel:'noreferrer',className:'button outline'},'Sumber Kaggle ↗')}),
    h('section',{className:'dataset-catalog'},...classes.map(c=>h('article',{className:'species-card',key:c.key},h(Specimen,{item:c}),h('div',{className:'species-count'},h('strong',null,fmt(c.train+c.validation+c.test)),h('span',null,'gambar bersih'))))),
    h('div',{className:'dataset-split panel'},
      h('div',{className:'panel-heading'},h('h2',null,'Pembagian dataset'),h('span',{className:'muted'},fmt(audit.clean_images)+' gambar')),
      h('div',{className:'split-visual','aria-label':'Train '+totals.train+', validation '+totals.validation+', test '+totals.test},...Object.entries(totals).map(([s,n])=>h('div',{key:s,className:'split-'+s,style:{width:(n/audit.clean_images*100)+'%'}}))),
      h('div',{className:'split-legend'},...Object.entries(totals).map(([s,n])=>h('span',{key:s},h('i',{className:'split-'+s}),s[0].toUpperCase()+s.slice(1),' ',h('b',null,fmt(n))))),
      h(DataTable,{headers:['Kelas','Train','Validation','Test','Total'],rows})
    ),
    h('section',{className:'audit-panel'},h('div',{className:'section-intro'},h('h2',null,'Audit kualitas data'),h('p',null,'Fingerprint SHA-256 dihitung dari piksel RGB. Satu salinan tomat pada train dihapus. Split bawaan dataset dipertahankan.')),
      h('div',{className:'audit-values'},...[
        [audit.original_images,'Citra dataset asli'],[audit.selected_images_before_cleaning,'Citra subset awal'],[audit.identical_duplicates_removed,'Duplikat dihapus'],[audit.corrupt_images,'Citra rusak'],[audit.identical_groups_across_split,'Grup duplikat lintas split'],[audit.conflicting_label_groups,'Konflik label']
      ].map(([n,t])=>h('div',{key:t},h('strong',null,fmt(n)),h('span',null,t))))),
    h('div',{className:'scope-note'},h('strong',null,'Batasan audit'),h('span',null,'Hash piksel hanya mendeteksi gambar identik, bukan seluruh near-duplicate. Tidak ditambahkan augmentasi karena data asli sudah memenuhi minimum UAP.'))
  );
}
function Method(){
  const pipeline=[
    ['Audit & seleksi','6.999 gambar bersih dari lima kelas. Split train, validation, test dipertahankan.'],
    ['Preprocessing','RGB, resize bilinear 160 × 160. Normalisasi berada di arsitektur model.'],
    ['Training','CNN dari bobot acak; MobileNetV2 dari ImageNet, head training dan fine-tuning.'],
    ['Evaluasi & XAI','Checkpoint val_loss; test 1.000 citra, Macro-F1, confusion matrix dan Grad-CAM.']
  ];
  return h(React.Fragment,null,
    h(PageTitle,{title:'Metodologi',description:'Dua model, satu protokol evaluasi. Model dilatih di Colab dan digunakan ulang di Flask.'}),
    h('section',{className:'pipeline'},...pipeline.map(([title,detail],i)=>h('article',{key:title},h('div',{className:'step-no'},String(i+1).padStart(2,'0')),h('h2',null,title),h('p',null,detail)))),
    h('div',{className:'architecture-grid'},
      h('article',{className:'panel architecture scratch'},h('div',{className:'model-dotline'},h('i',{className:'model-dot scratch'}),'CNN Scratch'),h('h2',null,'CNN dari awal'),h('p',null,'Bobot awal acak; normalization 0–1.'),
        h('div',{className:'layer-flow'},...['Input RGB 160 × 160','Conv2D 32 → MaxPooling','Conv2D 64 → MaxPooling','Conv2D 128 → MaxPooling','Global Average Pooling','Dense 128 → Dropout 0,3','Softmax 5 kelas'].map(x=>h('span',{key:x},x))),
        h('p',{className:'muted'},'Adam 0,001 · 20 epoch · checkpoint epoch 18')),
      h('article',{className:'panel architecture transfer'},h('div',{className:'model-dotline'},h('i',{className:'model-dot transfer'}),'MobileNetV2'),h('h2',null,'Transfer learning'),h('p',null,'Backbone ImageNet; normalization −1 sampai 1.'),
        h('div',{className:'layer-flow'},...['Input RGB 160 × 160','MobileNetV2 backbone','Global Average Pooling','Dense 128 → Dropout 0,3','Softmax 5 kelas','Head 12 epoch','Fine-tuning 30 layer terakhir'].map(x=>h('span',{key:x},x))),
        h('p',{className:'muted'},'Fine-tuning 7 epoch; checkpoint epoch 3 · LR 0,00001 · BatchNormalization tetap beku.'))
    ),
    h('section',{className:'panel training-config'},h('h2',null,'Konfigurasi eksperimen'),h(DataTable,{headers:['Parameter','Nilai'],rows:[
      ['Ukuran input',config.image_size.join(' × ')+' RGB'],['Batch size',config.batch_size],['Seed',config.seed],
      ['Early stopping','Patience '+config.early_stopping_patience+' (val_loss)'],['Augmentasi','Tidak digunakan'],['CNN learning rate',config.cnn_lr],['Head learning rate',config.head_lr],['Fine-tuning learning rate',config.finetune_lr],['Test set',fmt(audit.split_counts.test)+' gambar']
    ]})),
    h('section',{className:'panel gate-method'},h('h2',null,'Penyaring input (fitur tambahan)'),h('p',{className:'muted'},'MobileNetV2 alpha 0,5 terpisah, backbone ImageNet dibekukan, Dense 128 dan output sigmoid. Training pada data valid serta sayuran lain/CIFAR-100; checkpoint epoch '+validatorSummary.bestEpoch+'. Ambang awal 99,31% dipilih dari validation; untuk demo lokal disesuaikan manual menjadi 50% setelah pengamatan foto. Model pembanding tetap tidak berubah.'),
      h('div',{className:'gate-method-flow'},h('span',null,'Foto RGB 160 × 160'),h('span',null,'→'),h('span',null,'Validasi input'),h('span',null,'→'),h('span',null,'Lolos: CNN + MobileNetV2 & Grad-CAM'),h('span',null,'/'),h('span',null,'Tidak lolos: hentikan prediksi'))),
    h('div',{className:'scope-note'},h('strong',null,'Deployment'),h('span',null,'React menampilkan antarmuka. Flask menerima foto dan menjalankan validator; jika lolos, kedua model Keras dan Grad-CAM dijalankan. Bobot tidak dilatih ulang.'))
  );
}
const pageViews={beranda:Home,prediksi:Predict,evaluasi:Evaluation,dataset:Dataset,metode:Method};
function getPage(){
  const id=window.location.hash.slice(1);
  return Object.prototype.hasOwnProperty.call(pageViews,id)?id:'beranda';
}
export default function App(){
  const [page,setPage]=useState(getPage);
  const [compact,setCompact]=useState(false);
  useEffect(()=>{
    const onHash=()=>{setPage(getPage());window.scrollTo({top:0,behavior:'auto'});};
    window.addEventListener('hashchange',onHash);
    return()=>window.removeEventListener('hashchange',onHash);
  },[]);
  const View=pageViews[page];
  return h('div',{className:'workspace'+(compact?' sidebar-compact':'')},
    h('a',{className:'skip-link',href:'#main-content',onClick:e=>{e.preventDefault();document.getElementById('main-content').focus();}},'Lewati navigasi'),
    h(Header,{page,compact,onToggle:()=>setCompact(v=>!v)}),
    h('div',{className:'workspace-main'},
      h('div',{className:'workspace-top'},h('span',null,'SayurVision',h('span',{className:'crumb-divider','aria-hidden':true},' / '),h('b',null,pages.find(([id])=>id===page)[1])),
        h('span',{className:'workspace-tag'},'CNN Scratch',h('span',{'aria-hidden':true},' / '),'MobileNetV2')),
      h('main',{id:'main-content',className:'main-shell',tabIndex:-1},h('div',{className:'page-content',key:page},h(View))),
      h(Footer)
    )
  );
}
