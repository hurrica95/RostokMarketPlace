function plantSVG(cat, tint){
  const shapes = {
    komnatnye: `<path d="M60 96C60 96 44 60 60 30C76 60 60 96 60 96Z" fill="${tint[0]}"/><path d="M60 96C60 96 32 74 22 46C54 50 60 96 60 96Z" fill="${tint[1]}"/><path d="M60 96C60 96 88 74 98 46C66 50 60 96 60 96Z" fill="${tint[2]}"/><rect x="46" y="96" width="28" height="16" rx="3" fill="#1C2A21" stroke="#2C3F32"/>`,
    sukkulenty: `<g>${[0,1,2,3,4,5].map(i=>{const a=i*60;const x=60+Math.cos(a*Math.PI/180)*22,y=76+Math.sin(a*Math.PI/180)*14;return `<ellipse cx="${x}" cy="${y}" rx="16" ry="10" fill="${tint[i%3]}" transform="rotate(${a} ${x} ${y})"/>`}).join('')}<circle cx="60" cy="76" r="10" fill="${tint[0]}"/><rect x="44" y="98" width="32" height="14" rx="3" fill="#1C2A21" stroke="#2C3F32"/></g>`,
    kaktusy: `<rect x="48" y="40" width="24" height="60" rx="12" fill="${tint[0]}"/><rect x="24" y="58" width="18" height="34" rx="9" fill="${tint[1]}"/><rect x="78" y="50" width="18" height="42" rx="9" fill="${tint[2]}"/><rect x="42" y="98" width="36" height="14" rx="3" fill="#1C2A21" stroke="#2C3F32"/>`,
    ekzotika: `<path d="M60 92C60 92 40 78 38 56C56 60 60 92 60 92Z" fill="${tint[1]}"/><path d="M60 92C60 92 80 78 82 56C64 60 60 92 60 92Z" fill="${tint[2]}"/><circle cx="38" cy="55" r="4" fill="#0C120E"/><circle cx="82" cy="55" r="4" fill="#0C120E"/><rect x="46" y="92" width="28" height="16" rx="3" fill="#1C2A21" stroke="#2C3F32"/>`,
    cherenki: `<path d="M60 100V38" stroke="${tint[0]}" stroke-width="5" stroke-linecap="round"/><ellipse cx="60" cy="34" rx="14" ry="9" fill="${tint[1]}" transform="rotate(-15 60 34)"/><ellipse cx="60" cy="50" rx="12" ry="8" fill="${tint[2]}" transform="rotate(20 60 50)"/><rect x="46" y="98" width="28" height="14" rx="3" fill="#1C2A21" stroke="#2C3F32"/>`,
    semena: `<path d="M40 66C40 52 48 44 60 44C72 44 80 52 80 66C80 80 60 96 60 96C60 96 40 80 40 66Z" fill="${tint[0]}" stroke="#1C2A21"/>${[0,1,2,3].map(i=>`<circle cx="${50+i*7}" cy="${64+((i%2)*8)}" r="3.4" fill="${tint[2]}"/>`).join('')}`,
  };
  return `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">${shapes[cat]||shapes.komnatnye}</svg>`;
}
const TINT_SETS = [
  ['#4E9E4B','#7ED957','#9FE870'],
  ['#3E8C6B','#5FBF57','#B6F98C'],
  ['#5C8A3E','#8FD65E','#C7F58E'],
];

document.querySelectorAll('[data-plant]').forEach((el,i)=>{
 el.innerHTML=plantSVG(el.dataset.plant,TINT_SETS[i%3]);
});
