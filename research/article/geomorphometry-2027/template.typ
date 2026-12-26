// Two-column A4 layout of the Geomorphometry 2027 pieces. Read by build.py.
#let piece(title: "", author: "", affiliation: "", body) = {
  set document(title: title, author: author)
  set page(
    paper: "a4", margin: (x: 18mm, top: 19mm, bottom: 17mm), columns: 2,
    header: text(8pt, fill: luma(90))[Prepared for submission to Geomorphometry 2027 #h(1fr) #context counter(page).display("1 / 1", both: true)],
    header-ascent: 5mm,
  )
  set columns(gutter: 7mm)
  set text(font: "TeX Gyre Termes", size: 10pt, lang: "en", region: "gb", number-type: "lining")
  show math.equation: set text(font: "TeX Gyre Termes Math")
  set par(justify: true, leading: 0.52em, spacing: 0.52em, first-line-indent: 3.5mm)
  set math.equation(numbering: "(1)")
  show math.equation.where(block: true): set block(spacing: 0.8em)
  show heading: it => block(above: 1.0em, below: 0.55em, sticky: true, text(10.5pt, weight: "bold", it.body))
  set figure(numbering: none, gap: 1mm)
  show figure: set block(above: 0.9em, below: 0.9em)
  show figure.caption: it => align(left, text(8.5pt, par(justify: false, leading: 0.45em, it.body)))
  place(top, scope: "parent", float: true, clearance: 5mm, {
    set par(first-line-indent: 0mm, justify: false)
    block(below: 3.2mm, text(16pt, weight: "bold", hyphenate: false, title))
    block(below: 1.8mm, text(10.5pt, author))
    text(9.5pt, style: "italic", affiliation)
  })
  body
}

#let tab(caption, columns: (), align: (), ..cells) = block(above: 0.9em, below: 1.0em, breakable: false, {
  set par(first-line-indent: 0mm, justify: false, leading: 0.45em)
  set text(8.5pt)
  block(below: 1.4mm, caption)
  table(
    columns: columns, align: align, stroke: none,
    inset: (x, y) => (left: 0mm, right: 0.6mm, y: 0.95mm),
    table.hline(stroke: 0.8pt), ..cells, table.hline(stroke: 0.8pt),
  )
})

#let small(body) = block(above: 0.9em, { set text(8.5pt); set par(first-line-indent: 0mm, leading: 0.45em); body })
#let refs(body) = {
  set text(8.5pt)
  set par(first-line-indent: 0mm, hanging-indent: 5mm, justify: false, leading: 0.45em, spacing: 0.5em)
  body
}
