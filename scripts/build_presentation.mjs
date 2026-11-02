/** Optional PPTX builder using the bundled @oai/artifact-tool runtime.
 * The scientific analysis itself requires only the Python environment.
 * Requires CODEX_PRIMARY_RUNTIME_NODE_MODULES and CODEX_PRIMARY_RUNTIME_PYTHON.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {fileURLToPath, pathToFileURL} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const modules = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
const python = process.env.CODEX_PRIMARY_RUNTIME_PYTHON;
if (!modules || !python) throw new Error('This optional builder needs the artifact authoring runtime. Edit the supplied PPTX directly in PowerPoint otherwise.');
const runtimeRequire = createRequire(path.join(modules, 'artifact-resolver.cjs'));
const {Presentation, PresentationFile} = await import(pathToFileURL(runtimeRequire.resolve('@oai/artifact-tool')).href);
const skill = process.env.HAWAII_PRESENTATION_SKILL_DIR;
if (!skill) throw new Error('Set HAWAII_PRESENTATION_SKILL_DIR to the presentations skill root for optional export validation.');
const {finalizePresentation} = await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);

const stage = path.join(root, 'build/presentation');
await fs.mkdir(stage, {recursive:true});
const output = path.join(root,'presentation/Hawaii_SST_Presentation.pptx');
const slides = JSON.parse(await fs.readFile(path.join(root,'presentation/slides_content.json'),'utf8'));
const deck = Presentation.create({slideSize:{width:1280,height:720}});
const C = {ink:'#14344B', teal:'#087E8B', coral:'#D8683B', pale:'#EEF4F6', muted:'#527184', white:'#FFFFFF'};
const font='DejaVu Sans';

function rect(slide,name,left,top,width,height,fill) {
  return slide.shapes.add({geometry:'rect',name,position:{left,top,width,height},fill,
    line:{style:'solid',fill:'none',width:0}});
}

function text(slide,name,value,left,top,width,height,size=28,color=C.ink,bold=false) {
  const shape=slide.shapes.add({geometry:'textbox',name,position:{left,top,width,height},fill:'none',
    line:{style:'solid',fill:'none',width:0}});
  shape.text=value;
  shape.text.style={typeface:font,fontSize:size,color,bold,wrap:'square',autoFit:'none',
    insets:0,verticalAlignment:'top',alignment:'left'};
  return shape;
}

async function picture(slide,filename,left,top,width,height) {
  const bytes=await fs.readFile(path.join(root,'presentation/figures',filename));
  slide.images.add({name:'scientific-figure',blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),
    contentType:'image/png',alt:filename.replaceAll('_',' '),fit:'contain',position:{left,top,width,height}});
}

for (const [i,content] of slides.entries()) {
  const slide=deck.slides.add();
  slide.background.fill=content.kind==='cover'?C.ink:C.white;
  if(content.kind==='cover') {
    rect(slide,'accent',58,65,100,6,C.coral);
    text(slide,'cover-title','Ocean temperature changes\naround Hawaiʻi',58,145,1150,160,57,C.white,true);
    text(slide,'cover-subtitle',content.subtitle,62,330,1080,95,27,'#C4DDE5');
    text(slide,'cover-metric',content.metric,58,515,1150,95,62,'#F1A17D',true);
    text(slide,'cover-source','NOAA OISST v2.1 monthly means',62,660,1050,30,17,'#C4DDE5');
  } else {
    rect(slide,'title-rule',54,30,8,58,C.teal);
    text(slide,'title',content.title,82,37,1130,70,40,C.ink,true);
    if(content.kind==='figure') {
      text(slide,'figure-takeaway',content.callout.replaceAll('\n','. '),58,111,1150,40,22,C.teal,true);
      await picture(slide,content.figure,48,158,1184,491);
      const caption=content.figure.startsWith('fig01')?'Annual anomalies relative to 1991-2020. Descriptive least-squares trend.':
        content.figure.startsWith('fig02')?'Equal ten-year calendar-month climatologies. Change = later minus earlier.':
        content.figure.startsWith('fig03')?'Mean annual SST, 2016-2025 minus 1982-1991. Native 0.25° grid.':
        '1991-2020 mean annual SST. Study bounds select grid-cell centers.';
      text(slide,'figure-caption',caption,62,654,1120,28,15,C.muted);
    } else if(content.kind==='conclusion') {
      text(slide,'conclusion-number',content.metric,63,165,1120,135,96,C.coral,true);
      text(slide,'conclusion-subtitle',content.subtitle,65,320,1100,60,31,C.ink);
      for(const [j,line] of content.lines.entries())
        text(slide,`conclusion-line-${j}`,line,65,440+j*80,1110,63,27,C.ink,j===0);
    } else {
      for(const [j,line] of content.lines.entries()) {
        const y=176+j*108;
        text(slide,`item-index-${j}`,String(j+1).padStart(2,'0'),65,y+3,76,55,30,C.teal,true);
        text(slide,`item-text-${j}`,line,158,y,1050,74,30,C.ink,j===0);
        if(j<content.lines.length-1)rect(slide,`item-rule-${j}`,158,y+84,1000,1,'#DCE5E9');
      }
    }
    text(slide,'source','NOAA OISST v2.1. Methods and sources in speaker notes.',62,692,1100,20,12,C.muted);
    text(slide,'slide-number',String(i+1),1204,692,35,20,12,C.muted);
  }
  slide.speakerNotes.text=content.notes+'\n\nhttps://www.ncei.noaa.gov/products/optimum-interpolation-sst\nhttps://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html\nhttps://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/';
  const png=await deck.export({slide,format:'png',scale:1});
  await fs.writeFile(path.join(stage,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
  const layout=await slide.export({format:'layout'});
  await fs.writeFile(path.join(stage,`slide-${i+1}.layout.json`),await layout.text());
}

const candidate=path.join(stage,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidate);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:output,
  pythonExecutable:python,
  integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
  requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
  fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
  receiptPath:path.join(stage,'presentation.validation.json')});
console.log(JSON.stringify({slides:slides.length,finalPath:output,validation:result},null,2));
