import sharp from 'sharp'; import { existsSync, mkdirSync } from 'node:fs';
const M={forms:'forms','qs-grc':'shield','qs-assets':'assets','qs-vc':'webcam','arth-pay':'pay',mosip:'idcard',proofrun:'phone','drawings-shelf':'drawings',novel:'novel',manga:'manga'};
const A='../../site/assets/', P='../', D='./';
for (const [id,n] of Object.entries(M)) {
  const src=existsSync(`${D}final/${n}.png`)?`${D}final/${n}.png`:`${D}out/${n}.png`; const wide=n==='forms'||n==='drawings';
  const bg={background:'#64badd'};
  await sharp(src).flatten(bg).resize(wide?1520:760,760,{fit:'cover'}).webp({quality:84}).toFile(`${A}niches/${id}.webp`);
  await sharp(src).flatten(bg).resize(wide?915:440,440,{fit:'cover'}).webp({quality:80}).toFile(`${A}niches/${id}-s.webp`);
  const fr=[...Array(9)].map((_,i)=>`${D}final/${n}_0${i}.png`);
  if (fr.every(existsSync)) { const w=wide?915:440; await sharp({create:{width:w*9,height:440,channels:3,background:'#64badd'}}).composite(await Promise.all(fr.map(async(f,i)=>({input:await sharp(f).flatten(bg).resize(w,440,{fit:'cover'}).png().toBuffer(),left:i*w,top:0})))).webp({quality:74}).toFile(`${A}niches/${id}-f.webp`); }
}
await sharp(P+'art-skater.jpg').extract({left:330,top:30,width:400,height:738}).webp({quality:90}).toFile(A+'art-skater.webp'); await sharp(P+'art-selfportrait.jpg').extract({left:320,top:70,width:378,height:698}).webp({quality:90}).toFile(A+'art-selfportrait.webp');
mkdirSync(A+'blog',{recursive:true}); for (const b of ['inline-silent-voice','inline-ux-brain','koe-no-katachi','inline-zeigarnik','inline-tutorial']) await sharp(`${P}blog-images/${b}.png`).webp({quality:80}).toFile(`${A}blog/${b}.webp`);
