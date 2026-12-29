.pragma library

// Rows can be nested inside reusable groups, repeaters and editor cards.
function owner(item) {
    for (let p = item.parent; p; p = p.parent)
        if (p.compactSettings !== undefined)
            return p;
    return null;
}

function revealPane(item, page) {
    if (!page?.compactSettings)
        return;
    for (let p = item; p && p !== page; p = p.parent) {
        if (p.pane && page.availablePanes.some(option => option.value === p.pane)) {
            page.requestedPane = p.pane;
            return;
        }
    }
}

// Tell the page that `item` holds something only the advanced view shows, and on which pane.
function noteAdvanced(item) {
    const page = owner(item);
    if (!page || page.advancedPanes === undefined)
        return;
    let pane = "";
    for (let p = item; p && p !== page && !pane; p = p.parent)
        pane = p.pane || "";
    if (!page.advancedPanes.includes(pane))
        page.advancedPanes = page.advancedPanes.concat([pane]);
}
