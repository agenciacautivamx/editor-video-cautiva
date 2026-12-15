function P(l,mn){return l.property(mn);}
function TR(l){return l.property("ADBE Transform Group");}
function eff(l,mn){try{return l.property("ADBE Effect Parade").addProperty(mn);}catch(e){return null;}}
function setp(e,mn,v){try{e.property(mn).setValue(v);}catch(x){}}
function imp(p){return app.project.importFile(new ImportOptions(new File(p)));}
var EXP_POP = "var t=time-inPoint;var o=outPoint-time;var k=t<0?0:1-Math.exp(-9*t)*Math.cos(17*t);var q=o<0.12?Math.max(0,o/0.12):1;[value[0]*k*q,value[1]*k*q]";
var EXP_SLAM = "var t=time-inPoint;var k=t<0?0:1+2.2*Math.exp(-14*t);var o=outPoint-time;var q=o<0.1?Math.max(0,o/0.1):1;[value[0]*k*q,value[1]*k*q]";
var EXP_FADE = "var t=time-inPoint;var o=outPoint-time;Math.min(1,t/0.08,o/0.1)*value";
var EXP_SLIDEUP = "var t=time-inPoint;var e=t<0?0:1-Math.exp(-11*t);value+[0,70*(1-e)]";
var EXP_ANCH = "var r=sourceRectAtTime(time,false);[r.left+r.width/2,r.top+r.height/2]";
function TXT(c,txt,font,size,col,x,y,tin,tout,anim,o){
  var l=c.layers.addText(txt);var st=l.property("ADBE Text Properties").property("ADBE Text Document");var td=st.value;
  td.resetCharStyle();td.font=font;td.fontSize=size;td.applyFill=true;td.fillColor=col;td.applyStroke=false;
  td.justification=ParagraphJustification.CENTER_JUSTIFY;td.tracking=(o.tr||0);st.setValue(td);try{if(st.value.fontObject.isSubstitute)AVISOS.push("No está instalada la letra "+font);}catch(e){}
  var T=TR(l);T.property("ADBE Anchor Point").expression=EXP_ANCH;T.property("ADBE Position").setValue([x,y]);
  l.inPoint=tin;l.outPoint=tout;l.motionBlur=true;
  T.property("ADBE Opacity").expression=EXP_FADE;
  if(anim=="pop")T.property("ADBE Scale").expression=EXP_POP+(o.fit?";var rr=sourceRectAtTime(time,false);var ff=Math.min(1,"+o.fit+"/rr.width);[value[0]*k*q*ff,value[1]*k*q*ff]":"");
  if(anim=="slam")T.property("ADBE Scale").expression=EXP_SLAM;
  if(anim=="slideUp")T.property("ADBE Position").expression=EXP_SLIDEUP;
  if(o.glow){var g=eff(l,"ADBE Glo2");if(g){setp(g,"ADBE Glo2-0002",40);setp(g,"ADBE Glo2-0003",60);setp(g,"ADBE Glo2-0004",0.8);}}
  if(o.shadow){var d=eff(l,"ADBE Drop Shadow");if(d){setp(d,"ADBE Drop Shadow-0002",180);setp(d,"ADBE Drop Shadow-0004",8);setp(d,"ADBE Drop Shadow-0005",30);}}
  return l;
}
function RECT(c,name,w,h,x,y,round,fillOp,strokeOp,col,tin,tout){
  var l=c.layers.addShape();l.name=name;var g=l.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
  var cc=g.property("ADBE Vectors Group");var r=cc.addProperty("ADBE Vector Shape - Rect");
  r.property("ADBE Vector Rect Size").setValue([w,h]);r.property("ADBE Vector Rect Roundness").setValue(round);
  if(strokeOp>0){var s=cc.addProperty("ADBE Vector Graphic - Stroke");s.property("ADBE Vector Stroke Color").setValue([1,1,1]);
    s.property("ADBE Vector Stroke Width").setValue(3);s.property("ADBE Vector Stroke Opacity").setValue(strokeOp);}
  var f=cc.addProperty("ADBE Vector Graphic - Fill");f.property("ADBE Vector Fill Color").setValue(col);f.property("ADBE Vector Fill Opacity").setValue(fillOp);
  TR(l).property("ADBE Position").setValue([x,y]);l.inPoint=tin;l.outPoint=tout;l.motionBlur=true;
  TR(l).property("ADBE Opacity").expression=EXP_FADE;return l;
}
function RAMP(l,sp,sc,ep,ec,shape){var e=eff(l,"ADBE Ramp");if(!e)return;setp(e,"ADBE Ramp-0001",sp);setp(e,"ADBE Ramp-0002",sc);setp(e,"ADBE Ramp-0003",ep);setp(e,"ADBE Ramp-0004",ec);setp(e,"ADBE Ramp-0005",shape);}
