const words={
 solids:['实心多边形','Filled polygons'],estimated:['数值估计','Area estimate'],bounds:['面积范围','Bounds'],
 triangle:['正三角形','Triangle'],square:['正方形','Square'],
 solidGuide:['橙色线随同一顶点转动，浅橙色标出完整的实心多边形。每环中心回到起点，标记方向净转 360°/n。切换滑块范围会保留当前姿态。','The orange radius follows one vertex. The orange tint marks the full polygon interior. A centre loop advances the marked direction by 360°/n. Changing the slider range preserves the pose.'],
 polyNote:['蓝色区域为数值外包。这里使用外接圆半径 1，计算包含实心内部。多边形结果尚未严格认证。','The blue region approximates the entire sweep, including the interior. Both polygons have circumradius 1. Their area estimates have no rigorous certificate.'],
 polyObs:['路径在各节点之间以线性方式同时插值中心与角度。橙色半径用于跟踪同一个顶点。','The centre and angle vary linearly between knots. The orange radius tracks a single vertex throughout the turn.'],
 polyHow:['初始实心多边形与运动过程中各条边的扫掠取并集。用相邻姿态的凸包独立复核，并为显示轮廓加上插值余量。','Take the union of the initial solid and the sweeps of all its edges. A separate check uses convex hulls of consecutive poses. The displayed outline includes an interpolation allowance.'],
 limitTitle:['射线越来越多会怎样？','As the ray count grows'],
 limitText:['Aₙ 是 n 射线完整旋转的面积下确界。允许回转时，Aₙ 仍趋于 π，差值 π − Aₙ 的量级为 1/n。对齐初始中心后，接近最优的扫掠区域也趋于单位圆盘。','Aₙ is the infimum over continuous full turns of an n-ray star. Even with reversals, Aₙ tends to π and the gap π − Aₙ has order 1/n. With initial centres aligned, near-optimal sweeps approach the unit disk.'],
 papers:['证明、轨迹与校验程序 ↗','Proofs, paths and verification code ↗'],
 title:['等角射线的旋转扫掠','Rotating regular stars'],
 subtitle:['3–8 射线 · 单臂长 1 · 连续旋转一周','3–8 rays · Unit arms · One full rotation'],
 repo:['项目仓库 ↗','Project on GitHub ↗'],
 out:['缩小','Zoom out'],in:['放大','Zoom in'],fit:['恢复全图','Fit view'],angle:['提升角','Lifted angle'],
 canvas:['射线、扫掠区域与中心轨迹。滚轮缩放，拖动平移。','Unit rays, sweep and centre path. Scroll to zoom and drag to pan.'],
 sweep:['扫掠外包','Sweep cover'],base:['公共区域外包','Common cover'],tag:['标记射线','Tracked arm'],path:['中心轨迹','Centre path'],
 midline:['滑动中线与当前路径','Midline and current slide'],tip:['细刺抽样 · 加粗','Sampled tips · enlarged'],
 progress:['路径进度','Path progress'],single:['单次中心环','One centre loop'],play:['播放','Play'],pause:['暂停','Pause'],replay:['重播','Replay'],
 prev:['上一段','Previous interval'],next:['下一段','Next interval'],reset:['路径归零','Restart path'],speed:['播放速度','Playback speed'],
 mode:['射线数','Ray count'],area:['已验证面积上界','Verified area bound'],net:['每环净转角','Net turn per loop'],
 cycles:['转满 360° 所需环数','Loops for 360°'],back:['每环累计回转','Reverse turn per loop'],travel:['全周累计转角上界','Total angular travel'],
 inspect:['局部观察','Inspect'],left:['左侧尖端','Left tip'],right:['右侧尖端','Right tip'],center:['中心轨迹','Centre path'],reversal:['回转处','Reversal'],
 middle:['环的中点','Loop midpoint'],rays:['显示射线','Show rays'],boost:['显示细刺','Show fine tips'],border:['边界描线','Outline'],
 hint:['滚轮或双指缩放，最高 1024 倍。拖动平移，双击恢复全图。','Scroll or pinch to zoom up to 1024×. Drag to pan. Double-click to fit.'],
 details:['查看证明思路','How it works'],method:['运动规则与面积校验','Motion and area verification'],
 proof:['这条运动的面积上界','Area bound for this motion'],how:['如何构造运动','Constructing the path'],
 modelHead:['一环和一周有什么区别？','One loop or one full turn?'],
 model:['每根臂长 1，夹角相等，中心可以平移。橙色标记同一根臂。一个中心环结束时，中心回到起点，标记臂净转 360°/n。重复 n 环就转满一周，各环扫过的区域相同。切换进度范围时，当前姿态保持不变。','The unit arms are equally spaced and the centre may translate. Orange tracks the same arm throughout. Each loop closes the centre path and advances the arm by 360°/n. Repeating the loop n times makes a full turn over the same region. Changing the slider range preserves the pose.'],
 timeHead:['怎样读进度条？','Reading the timeline'],
 normalTime:['主进度条依次走过各个运动段。局部慢放只播放当前位置附近的几个相邻段。右上角显示累计的有向角，回转时数值会减小。','The main slider advances by segment. Local slow motion plays a few consecutive intervals near the current pose. The upper right shows the signed angle accumulated so far. It decreases during reversals.'],
 crossTime:['四射线的转动段数约有 48 万位十进制数字。主进度条按小单元定位，在单元内抽取一次实际滑动的姿态。全局画面会跳过大量快速往返。局部慢放按顺序走相邻动作，有些转角远小于 0.0000001°。','The number of turning strokes has about 484,000 decimal digits. The main timeline selects an actual sliding pose within each sampled cell. It skips vast numbers of rapid shuttles. Local slow motion follows adjacent actions in order. Some turns are much smaller than 0.0000001°.'],
 keysHead:['快捷键','Keyboard shortcuts'],keys:['数字 3–8 切换射线数，空格播放或暂停，方向键逐段移动，Shift 加方向键微移，L 切换局部慢放，0 恢复全图。','Use 3–8 to choose a star, Space to play or pause, arrow keys to step, Shift + arrow to nudge, L for local playback and 0 to fit.'],
 bound:['扫掠面积','Swept area'],howPoly:['蓝色多边形包含所有时刻的每一根臂。验证程序对运动区间作细分，用解析误差界控制弧与弦的差距，再用整数运算检查所有中间姿态。面积由整数坐标的鞋带公式给出。','The blue polygon contains every arm at all times. The verifier subdivides the motion and uses analytic chord-error bounds and integer separation tests to cover all intermediate poses. The shoelace formula gives the area from integer coordinates.'],
 howCross:['每次沿一根杆滑动时，另一根杆会扫出矩形。蓝色多边形包住这些矩形和横杆共有的短段。两端伸出的细刺另用投影长度积分估计。只要它们的总面积足够小，就能让完整刚性十字的扫掠面积低于所列上界。','When the centre slides along one bar, the other sweeps a rectangle. Blue covers the rectangles and the common part of the sliding bar. Projection integrals bound the extra area at the two ends. Including this cost still puts the full rigid sweep below the listed bound.'],
 crossObs:['十字沿一根杆往复滑动，同时交替微转。玫红色线条取自实际杆端位置，画面只抽取一部分并加粗。线条之间的空隙不能当作已扫过的面积。','The cross shuttles along one bar and makes tiny turns. The rose lines are selected, thickened samples of real tip positions. The gaps between samples do not indicate filled area.'],
 crossNote:['选择「左侧尖端」或「右侧尖端」再播放，能看到相邻滑动。关掉射线，可单独看细刺。','Select a tip and press Play to inspect consecutive slides. Hide the rays to see the fine tips on their own.'],
 thin:['把蓝区外全部面积除以初始伸出总长，得到这两段范围内平均竖向截面总长的上界，低于 0.0000001742。若单臂在原图占 200 像素，放大 1024 倍后这个平均值仍不到 0.036 像素。单根刺的最大宽度可能更大。','Dividing the total area outside blue by the initially exposed length bounds the mean vertical section across those two intervals by 0.0000001742. At 200 pixels per arm, even 1024× zoom puts this average below 0.036 pixels. Individual tips may be wider.'],
 crossTitle:['为什么杆端会伸出蓝区？','Why do the tips leave the blue region?'],
 crossRule:['采用有限的二分递归。每个半扇区净转 9°，再镜像并倒序拼接。十个半扇区组成一环。十字始终由四根单位臂组成。','A finite binary recursion produces a 9° half-sector. Reflecting it and reversing time joins it to the next half. Ten halves close a loop. All four arms retain unit length.'],
 obstruction:['仅靠蓝色主体无法放下水平和竖直的十字。竖杆要求中心高度在约 ±0.225 以内，而这条带中蓝区的横向跨度小于 1.953，横杆却长 2。初始时左右各伸出约 0.06993。','The blue region alone cannot hold an axis-aligned cross. The vertical bar restricts the centre height to about ±0.225. Within this strip the blue region spans less than 1.953 horizontally, while the bar is 2 units long. Each end initially protrudes by about 0.06993.'],
 normalNote:['蓝色轮廓包含整条连续运动。选择尖端可放大细看，用局部慢放跟踪相邻姿态。','The blue outline covers the continuous motion. Select a tip to zoom in and use local playback to follow nearby poses.'],
 n3:['三射线每环净转 120°，中间有密集的回转。观察标记臂，能看到它在同一小段角度内多次折返。','The triod gains 120° per loop, with many reversals. Watch the tracked arm cross the same narrow angular interval several times.'],
 n5:['五射线也有小幅回转。在一环结束前后，标记臂会经过同一方向多次，外轮廓上的细节比十字更局部。','This five-ray path also reverses. Near the seam, the tracked arm passes the same direction several times. Fine features are more localized than in the cross.'],
 n6:['六射线每环净转 60°。这条路径只有少量回转，放大后更容易看清杆端怎样贴着边界运动。','Each six-ray loop turns through a net 60°. The reversals are small. Zoom in to see how the tips follow the boundary.'],
 n7:['七射线这条路径的提升角严格递增，中心仍在移动。一环净转 360°/7，重复七次回到原姿态。','The lifted angle on this seven-ray path is strictly increasing while the hub moves. Each loop gains 360°/7 and seven loops restore the initial pose.'],
 n8:['八射线每环净转 45°。标记臂的角度会短暂减小，尽管轮廓整体看起来接近圆形。','The eight-ray star gains 45° per loop. The tracked angle briefly decreases even though the overall outline looks nearly circular.'],
 foot:['射线显示已验证的面积上界，多边形显示数值估计。尚未证明全局最优。线宽和抽样不参与证明。','Stars show verified upper bounds. Filled polygons show estimates. Global optimality remains open. The proofs are independent of drawing widths and frame sampling.'],
 download:['导出当前运动数据','Save motion data'],jump:['跳转','Go'],goSegment:['定位到指定段','Go to interval'],localSeek:['局部路径进度','Local progress'],localOn:['局部慢放','Local slow motion'],localOff:['退出慢放','Exit slow motion'],
 invalid:['请输入范围内的整数。','Enter an integer in range.'],address:['输入整周内的运动段号，从 1 开始','Interval in the full turn, starting at 1'],addressR:['输入整周内的小单元编号，从 1 开始','Cell in the full turn, starting at 1'],
 pos:['正转','Forward'],neg:['回转','Reverse'],flat:['平移','Slide'],end:['终点','End'],localEnd:['局部末端','Window end'],cell:['小单元','Cell'],step:['段','Interval'],stay:['停留','Hold'],
 tinyPos:['微正转','Tiny turn'],tinyNeg:['微回转','Tiny reversal']
};
const $=id=>document.getElementById(id),DATA=JSON.parse($('rays-data').textContent);
const {deg,TAU}=RayModel;
let lang=1;
const t=k=>words[k][lang],both=(zh,en)=>lang?en:zh,clamp=(x,a,b)=>Math.max(a,Math.min(x,b)),fmt=n=>n.toLocaleString('en-US');
const memo=new Map(),versions=[...document.querySelectorAll('.variant')];
let mode=4,motion,playing=false,last=0,raf=0;
let single=true,loopNo=0,idx=0n,sub=0,local=false,low=0n,high=1n;
const slider=$('progress');
function setText(id,s){$(id).textContent=s}
function show(id,yes){$(id).hidden=!yes}
function angleLabel(n){return String(Number((360/n).toFixed(7)))+'°'}
function icon(n,x,r,first=0){
 let s='';
 for(let i=first;i<n;i++){
   const a=i*TAU/n;
   s+='M'+x+' '+x+'L'+(x+r*Math.cos(a)).toFixed(2)+' '+(x+r*Math.sin(a)).toFixed(2);
 }
 return s;
}
function syncLabels(){
 const {n,data:d,cross,solid}=motion;
 setText('subtitle',solid?both('实心多边形 · 外接圆半径 1 · 连续旋转一周','Filled polygon · Circumradius 1 · One full turn'):t('subtitle'));
 setText('objectLabel',solid?both('显示多边形','Show polygon'):t('rays'));
 setText('tagLabel',solid?both('标记半径','Tracked radius'):t('tag'));
 setText('modelText',t(solid?'solidGuide':'model'));
 setText('proofLabel',t(solid?'estimated':'proof'));
 show('intervalRow',!solid);show('theory',!solid);
 if(!solid)setText('interval',d.lower+' ≤ A'+String.fromCharCode(8320+n)+' < '+d.bound);
 $('logoArms').setAttribute('d',icon(n,20,13,1));
 for(const el of versions){
   const poly=el.classList.contains('solid'),k=poly?el.dataset.n:Number(el.dataset.n);
   const label=poly?t(k):k+both(' 射线',' rays');
   const b=el.querySelector('b').textContent;
   el.setAttribute('aria-pressed',String(k===mode));
   el.setAttribute('aria-label',label+(poly?both('，面积约为 ',' · area about '):both('，面积小于 ',' · area below '))+b);
   const shape=poly?(k==='triangle'?'M11 2L21 19H1Z':'M3 3H19V19H3Z'):icon(k,11,8.6);
   el.querySelector('span').innerHTML='<svg viewBox="0 0 22 22" aria-hidden="true"><path d="'+shape+'"/></svg>'+label;
 }
 setText('val1',angleLabel(n));setText('stat2',t(cross?'travel':'back'));
 setText('val2',cross?'≤ '+d.variation+' rad':motion.back.toFixed(7)+'°');
 setText('val3',n+both(' 环',' loops'));
 setText('legendBase',solid?both('数值轮廓','Numerical outline'):t(cross?'base':'sweep'));setText('pathText',t(cross?'midline':'path'));
 setText('tipText',t('tip'));setText('traceText',t('path'));show('tipsBox',cross);
 setText('left',solid?both('左侧顶点','Left vertex'):t('left'));setText('right',solid?both('右侧顶点','Right vertex'):t('right'));
 setText('reversal',t(!cross&&motion.back===0?'middle':'reversal'));
 setText('obTitle',solid?t(d.id):cross?t('crossTitle'):n+both(' 射线的运动','-ray motion'));
 setText('observation',t(solid?'polyObs':cross?'crossObs':'n'+n));setText('note',t(solid?'polyNote':cross?'crossNote':'normalNote'));
 setText('fullBound',t('bound')+(solid?' ≈ '+d.estimate.toFixed(5):' ≤ '+d.full));
 show('crossDetail',cross);
 if(cross){
   setText('baseSize',both('蓝色主体面积 = ','Common cover = ')+d.area);
   setText('additional',both('细刺额外面积 ≤ ','Extra tip area ≤ ')+d.extra);
   setText('sum',both('两项相加 < ','Total < ')+d.bound);
 }
 setText('accuracy',t(solid?'polyHow':cross?'howCross':'howPoly'));
 show('obstruction',cross);setText('obstruction',t('obstruction'));
 show('thin',cross);setText('thin',t('thin'));
 const S=n+1,turn=Number((360/(S*n)).toFixed(7));
 setText('explanation',cross?t('crossRule'):both(
    '相邻节点之间，中心与提升角分别作线性插值。每段扇区净转 '+turn+'°，将中心路径顺时针旋转 360°/'+S+' 后重复，共 '+S+' 段构成一环。',
    'Centre and lifted angle interpolate linearly between knots. Each sector gains '+turn+'°. Rotate the centre path clockwise by 360°/'+S+' for the next sector. A loop contains '+S+' sectors.'));
 setText('formula',solid?both('一环共 '+fmt(motion.per)+' 个运动段。',fmt(motion.per)+' intervals per loop.'):cross?both('每个半扇区有 '+fmt(motion.M)+' 个小单元。递归深度依次为 ','Each half-sector contains '+fmt(motion.M)+' cells. The recursion depths are ')+d.levels.join(' → ')+both('。','.') :
   both('一环共 '+fmt(motion.per)+' 个运动段，外包多边形有 '+fmt(d.vertex)+' 个顶点。',fmt(motion.per)+' intervals per loop. The covering polygon has '+fmt(d.vertex)+' vertices.'));
 setText('timeText',t(cross?'crossTime':'normalTime'));setText('sourceName',solid?both('路径数据 · ','Trajectory · ')+d.id+'.json':both('证书文件 · ','Certificate · ')+d.id+'.json');
 setText('addressName',t(cross?'addressR':'address'));syncLegend();
}
function syncLegend(){
 show('legendArm',$('rays').checked);show('legendTip',motion.cross&&$('tips').checked);
 show('legendPath',$('trace').checked);
}
function textUI(){
 document.documentElement.lang=lang?'en':'zh-CN';document.title=t('title')+both(' · 3–8 射线',' · 3–8 rays');
 setText('lang',lang?'中文':'English');
 document.querySelectorAll('[data-i]').forEach(el=>el.textContent=t(el.dataset.i));
 document.querySelectorAll('[data-a]').forEach(el=>{el.title=t(el.dataset.a);el.setAttribute('aria-label',el.title)});
 syncLabels();playLabel();localLabels();addressHint();
}
