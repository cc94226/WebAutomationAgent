const customCSS = `
    ::-webkit-scrollbar {
        width: 10px;
    }
    ::-webkit-scrollbar-track {
        background: #27272a;
    }
    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 0.375rem;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
`;
 
const styleTag = document.createElement("style");
styleTag.textContent = customCSS;
document.head.append(styleTag);
 
let labels = [];

function getCssSelector(element) {  
  if (element.tagName.toLowerCase() === 'html') {  
    return 'html';  
  }  
  let str = element.tagName.toLowerCase();  
  if (element.id) {  
    return str + '#' + element.id;  
  }  
  if (element.className) {  
    str += '.' + element.className.trim().replace(/\s+/g, '.');  
  }  
  const sibling = element.parentNode.children;  
  let index = 1;  
  for (let i = 0; i < sibling.length; i++) {  
    if (sibling[i] === element) {  
      return str + ':nth-child(' + index + ')';  
    }  
    if (sibling[i].tagName === element.tagName) {  
      index++;  
    }  
  }  
  return str;  
}

function getXPath(element) {  
  if (element.id) {  
    return `//*[@id="${element.id}"]`;  
  }  
  if (element === document.body) {  
    return '/html/body';  
  }  
  const ix = Array.from(element.parentNode.children).indexOf(element) + 1;  
  return `${getXPath(element.parentNode)}/${element.tagName.toLowerCase()}[${ix}]`;  
}

function unmarkPage() {
  // Unmark page logic
  for (const label of labels) {
    document.body.removeChild(label);
  }
  labels = [];
}
 
function mergeElements(elements) {
  let mergedElements = [];
  let textContents = {};
 
  elements.forEach((element) => {
    // let existingBbox = {
    //   left: element.rects[0].left,
    //   top: element.rects[0].top,
    //   right: element.rects[0].right,
    //   bottom: element.rects[0].bottom
    // };
    if (element.rects.length > 1) {
      // element.rects.forEach((bbox) => {
      // existingBbox.left = Math.min(existingBbox.left, bbox.left);
      // existingBbox.top = Math.min(existingBbox.top, bbox.top);
      // existingBbox.right = Math.max(existingBbox.right, bbox.right);
      // existingBbox.bottom = Math.max(existingBbox.bottom, bbox.bottom);})
      element.rects = [element.rects[0]];
      mergedElements.push(element);
    } else {
      mergedElements.push(element);
    }
  });
  return mergedElements;
}
 
function markPage() {
  unmarkPage();
 
  var bodyRect = document.body.getBoundingClientRect();
 
  var items = Array.prototype.slice
    .call(document.querySelectorAll("*"))
    .map(function (element) {
      var vw = Math.max(
        document.documentElement.clientWidth || 0,
        window.innerWidth || 0
      );
      var vh = Math.max(
        document.documentElement.clientHeight || 0,
        window.innerHeight || 0
      );
      var textualContent = element.textContent.trim().replace(/\s{2,}/g, " ");
      var elementType = element.tagName.toLowerCase();
      var ariaLabel = element.getAttribute("aria-label") || "";
      var name = element.getAttribute("name") || "";
      var id = element.getAttribute("id") || "";
      var cls = element.getAttribute("class") || "";
 
      var rects = [...element.getClientRects()]
        .filter((bb) => {
          var center_x = bb.left + bb.width / 2;
          var center_y = bb.top + bb.height / 2;
          var elAtCenter = document.elementFromPoint(center_x, center_y);
 
          return elAtCenter === element || element.contains(elAtCenter);
        })
        .map((bb) => {
          const rect = {
            left: Math.max(0, bb.left),
            top: Math.max(0, bb.top),
            right: Math.min(vw, bb.right),
            bottom: Math.min(vh, bb.bottom),
          };
          return {
            ...rect,
            width: rect.right - rect.left,
            height: rect.bottom - rect.top,
          };
        });
 
      var area = rects.reduce((acc, rect) => acc + rect.width * rect.height, 0);
 
      // Use the helper functions to get selectors  
      const cssSelector = getCssSelector(element);
      const xpath = getXPath(element);

      return {
        element: element,
        include:
          (element.tagName === "INPUT" ||
            element.tagName === "TEXTAREA" ||
            element.tagName === "SELECT" ||
            element.tagName === "BUTTON" ||
            element.tagName === "A" ||
            element.onclick != null ||
            window.getComputedStyle(element).cursor == "pointer" ||
            element.tagName === "IFRAME" ||
            element.getAttribute("role") === "tab" ||
            (element.tagName === "SPAN" &&
              element.ariaLabel === "gw-search-icon") ||
            // element.tagName === "OPTION" ||
            element.tagName === "VIDEO") &&
          element.getAttribute("class") != "gw-shortcutKey",
        area,
        rects,
        text: textualContent,
        type: elementType,
        ariaLabel: ariaLabel,
        name: name,
        id: id,
        cls: cls,
        cssSelector: cssSelector,  
        xpath: xpath
      };
    })
    .filter((item) => item.include && item.area >= 20);
 
  // Only keep inner clickable items
  items = items.filter(
    (x) => !items.some((y) => x.element.contains(y.element) && !(x == y))
  );
 
  let itemWithPartents = items.map((item) => {
    return {
      itemDetail: item,
      parentNode: item.element.parentNode,
    };
  });
 
  // only keep the most outer item among the items with the same content text
  // items = mergeElements(itemWithPartent);

  items = itemWithPartents
 
  // Function to generate random colors
  function getRandomColor() {
    var letters = "0123456789ABCDEF";
    var color = "#";
    for (var i = 0; i < 6; i++) {
      color += letters[Math.floor(Math.random() * 16)];
    }
    return color;
  }
 
  // Lets create a floating border on top of these elements that will always be visible
  items.forEach(function (item, index) {
    item.itemDetail.rects.forEach((bbox) => {
      newElement = document.createElement("div");
      var borderColor = getRandomColor();
      newElement.style.outline = `2px dashed ${borderColor}`;
      newElement.style.position = "fixed";
      newElement.style.left = bbox.left + "px";
      newElement.style.top = bbox.top + "px";
      newElement.style.width = bbox.width + "px";
      newElement.style.height = bbox.height + "px";
      newElement.style.pointerEvents = "none";
      newElement.style.boxSizing = "border-box";
      newElement.style.zIndex = 2147483647;
      // newElement.style.background = `${borderColor}80`;
 
      // Add floating label at the corner
      var label = document.createElement("span");
      label.textContent = index;
      label.style.position = "absolute";
      // These we can tweak if we want
      label.style.top = bbox.height + "px";
      label.style.left = "-15px";
      label.style.background = borderColor;
      // label.style.background = "black";
      label.style.color = "white";
      label.style.padding = "2px 4px";
      label.style.fontSize = "12px";
      label.style.borderRadius = "2px";
      newElement.appendChild(label);
 
      document.body.appendChild(newElement);
      labels.push(newElement);
      // item.element.setAttribute("-ai-label", label.textContent);
    });
  });
  const coordinates = items.flatMap((item) =>
    item.itemDetail.rects.map(({ left, top, width, height }) => ({
      x0: left,
      y0: top,
      x1: left + width,
      y1: top + height,
      x: (left + left + width) / 2,
      y: (top + top + height) / 2,
      type: item.itemDetail.type,
      text: item.itemDetail.text,
      ariaLabel: item.itemDetail.ariaLabel,
      name: item.itemDetail.name,
      id: item.itemDetail.id,
      cls: item.itemDetail.cls,
      cssSelector: item.itemDetail.cssSelector,
      xpath: item.itemDetail.xpath,
      parentNode: item.parentNode.outerHTML,
    }))
  );
  return coordinates;
}