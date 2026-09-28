// AE pre-build, corner rounding, Bridge A (AfterEffectsMCP execute-script body). 2026-09-27, verified read-back:
// card roundness 34, phone 88, pill roundness 20 at t=0 and t=1 while width animates 180 -> 420, no expression error.
// LESSON: add every child (Rect, Fill, Stroke) to a shape group FIRST, then re-fetch by name and set values.
// Adding a sibling invalidates earlier property references ("ReferenceError: Object is invalid").
var proj = app.project;
var comp = proj.items.addComp("PB_round_A_aemcp", 1920, 1080, 1, 4, 30);
function hex(h){ return [parseInt(h.substr(1,2),16)/255, parseInt(h.substr(3,2),16)/255, parseInt(h.substr(5,2),16)/255]; }
comp.layers.addSolid(hex("#FBFCFD"), "BG", 1920, 1080, 1); // opaque BG: see-frame composites onto white otherwise (09-13)
function roundRect(name, w, h, r, pos, fillHex, strokeHex, strokeW){
  var L = comp.layers.addShape(); L.name = name;
  L.property("ADBE Transform Group").property("ADBE Position").setValue(pos);
  L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").name = "Box";
  var v = L.property("ADBE Root Vectors Group").property("Box").property("ADBE Vectors Group");
  v.addProperty("ADBE Vector Shape - Rect");
  if (fillHex) v.addProperty("ADBE Vector Graphic - Fill");
  if (strokeHex) v.addProperty("ADBE Vector Graphic - Stroke");
  v = L.property("ADBE Root Vectors Group").property("Box").property("ADBE Vectors Group");
  var rect = v.property("ADBE Vector Shape - Rect");
  rect.property("ADBE Vector Rect Size").setValue([w, h]);
  rect.property("ADBE Vector Rect Roundness").setValue(r);
  if (fillHex) v.property("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(hex(fillHex));
  if (strokeHex){ var s = v.property("ADBE Vector Graphic - Stroke"); s.property("ADBE Vector Stroke Color").setValue(hex(strokeHex)); s.property("ADBE Vector Stroke Width").setValue(strokeW); }
  return L;
}
function rectOf(L){ return L.property("ADBE Root Vectors Group").property("Box").property("ADBE Vectors Group").property("ADBE Vector Shape - Rect"); }
roundRect("Answer card r34", 1080, 620, 34, [760, 540], "#FFFFFF", "#E1ECF0", 2);
var pillL = roundRect("TOP MATCH pill", 180, 40, 20, [760, 300], "#EBF9F8", null, 0);
var ps = rectOf(pillL).property("ADBE Vector Rect Size");
ps.setValueAtTime(0.5, [180, 40]); ps.setValueAtTime(1.5, [420, 40]);
// pill stays fully round at any width: roundness follows height / 2
rectOf(pillL).property("ADBE Vector Rect Roundness").expression = "content(\"Box\").content(\"Rectangle Path 1\").size[1] / 2;";
roundRect("Phone frame r88", 520, 1080, 88, [1560, 560], null, "#0B1320", 14);
return {comp: comp.name, layers: comp.numLayers};
