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
