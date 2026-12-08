const iconShapes = new Map([["home", [["path", {"d": "M3 10 12 3l9 7v11h-6v-7H9v7H3z"}]]], ["car", [["path", {"d": "m5 11 2-6h10l2 6M3 11h18v7H3zM5 18v3m14-3v3M7 14h1m8 0h1"}]]], ["box", [["path", {"d": "m12 3 9 5v9l-9 5-9-5V8zM3 8l9 5 9-5M12 13v9M7 5l9 5"}]]], ["user", [["circle", {"cx": "12", "cy": "7", "r": "4"}], ["path", {"d": "M4 21v-2a8 8 0 0 1 16 0v2"}]]], ["list", [["rect", {"x": "5", "y": "3", "width": "14", "height": "18", "rx": "2"}], ["path", {"d": "M9 8h6m-6 4h6m-6 4h4"}]]], ["check", [["circle", {"cx": "12", "cy": "12", "r": "9"}], ["path", {"d": "m8 12 3 3 5-6"}]]], ["pin", [["path", {"d": "M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 0 1 14 0z"}], ["circle", {"cx": "12", "cy": "10", "r": "2"}]]], ["route", [["circle", {"cx": "5", "cy": "5", "r": "2"}], ["circle", {"cx": "19", "cy": "19", "r": "2"}], ["path", {"d": "M5 7v5h14v5"}]]], ["clock", [["circle", {"cx": "12", "cy": "12", "r": "9"}], ["path", {"d": "M12 6v6l4 2"}]]], ["bell", [["path", {"d": "M5 17h14l-2-4V8a5 5 0 0 0-10 0v5zM10 21h4"}]]]]);
const heroShapes = [["circle", {"cx": "107", "cy": "46", "r": "32", "fill": "#294c7a"}], ["path", {"d": "M0 105L45 53 76 83 113 23 160 75V155H0Z", "fill": "#315d87"}], ["path", {"d": "M0 131L55 91 86 111 133 66 160 92V155H0Z", "fill": "#32817b"}], ["path", {"d": "M15 154C35 110 123 153 135 68", "stroke": "#dbe5f1", "stroke-width": "24", "fill": "none"}], ["path", {"d": "M15 154C35 110 123 153 135 68", "stroke": "#7b98b9", "stroke-width": "2", "stroke-dasharray": "6 8", "fill": "none"}], ["path", {"d": "M60 110l8-15h21l11 15", "fill": "#b5f7ce"}], ["rect", {"x": "55", "y": "110", "width": "51", "height": "24", "rx": "8", "fill": "#b5f7ce"}], ["rect", {"x": "71", "y": "99", "width": "17", "height": "9", "rx": "2", "fill": "#214a69"}], ["circle", {"cx": "66", "cy": "133", "r": "6", "fill": "#112a43"}], ["circle", {"cx": "95", "cy": "133", "r": "6", "fill": "#112a43"}], ["circle", {"cx": "133", "cy": "65", "r": "9", "fill": "#75e9b1", "stroke": "#fff", "stroke-width": "2"}], ["path", {"d": "M133 65l-18-35", "stroke": "#b5f7ce", "stroke-width": "2", "stroke-dasharray": "3 5"}]];

function makeSvg(viewBox, shapes) {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', viewBox);
  svg.setAttribute('aria-hidden', 'true');
  for (const [tag, attrs] of shapes) {
    const element = document.createElementNS(ns, tag);
    for (const [key, value] of Object.entries(attrs)) {
      element.setAttribute(key, value);
    }
    svg.append(element);
  }
  return svg;
}

function glyph(type) {
  const n = node('span', '', 'glyph');
  n.append(makeSvg('0 0 24 24', iconShapes.get(type) || iconShapes.get('list')));
  return n;
}

function art(kind, driver=false) {
  const k = kind === 'D';
  const n = node('div', '', 'hero');
  n.append(node('div', k ? 'ЗАМ ДАГУУ ХҮРГЭЛТ' : 'ХАМТЫН АЯЛАЛ', 'eyebrow'));
  const h = node('h2', driver ? 'Чиглэлээ хуваалц.' : k ? 'Нэг замаар' : 'Нэг чиглэл.');
  if (!driver) {
    h.append(document.createElement('br'), document.createTextNode(k ? 'хамт хүргэе.' : 'Хамтдаа.'));
  }
  n.append(
    h,
    node('p', k ? 'Чиглэл таарсан жолоочтой ачаагаа дайгаарай.' : 'Сул суудлаа хуваалцаж, замын ачааллыг багасгая.'),
    node('div', 'Байгальд ээлтэй сонголт', 'impact'),
    makeSvg('0 0 160 155', heroShapes)
  );
  return n;
}
