// ------------------------------------------------------------------
// IpeseEPFLletterTemplate.typ
// Typst port of IpeseEPFLLetterTemplate.tex + EPFLletter50.sty
// (corporate mode, narrow margins). Pandoc/Quarto template for format: typst.
// Canonical location: ~/MyTemplates/Letter/IpeseEPFLletterTemplate.typ
// ------------------------------------------------------------------

// --- unit identity (edit as needed) -------------------------------
#let unit-foot  = [SCI-STI-FM]
#let unit-head  = [EPFL Valais Wallis]
#let unit-head-md = [Industrial Process and Energy Systems Engineering]
#let sender-name = [Prof. François Marechal]

// Folder containing EPFLlogo50.pdf / EPFLcorp50.pdf.
#let letter-dir = "$if(epfl-letter-dir)$$epfl-letter-dir$$else$/Users/marech/MyTemplates/Letter/$endif$"

// ------------------------------------------------------------------
#set text(
  font: ("Helvetica Neue", "Helvetica", "Arial", "sans-serif"),
  size: 10.5pt,
  lang: "$if(lang)$$lang$$else$en$endif$",
)
#set par(justify: false)

// Page geometry: margins 20 mm at the edges; the body is padded on the
// left to mirror the LaTeX narrowmargins text block.
#set page(
  paper: "a4",
  margin: (top: 42mm, bottom: 42mm, left: 20mm, right: 20mm),
  header: context {
    let first = counter(page).get().first == 1
    place(top + left, dy: 10mm)[
      #grid(
        columns: (auto, 1fr, auto),
        image(letter-dir + "EPFLlogo50.pdf",
              height: if first { 10mm } else { 7mm }),
        [],
        align(right)[
          #text(weight: "bold", size: 10pt)[#unit-head]\\
          #text(size: 10pt)[#unit-head-md]
        ],
      )
    ]
  },
  footer: context {
    // red square, corporate logo, unit, sender block, rule + page number
    place(bottom + left, dy: -22mm)[
      #grid(
        columns: (auto, auto, 1fr, auto),
        column-gutter: 5.6pt,
        align(top)[#box(width: 6.5pt, height: 5.6pt, fill: red)],
        align(top)[#image(letter-dir + "EPFLcorp50.pdf", height: 5.8mm)],
        [
          #text(weight: "bold")[#unit-foot]\\
          #text(weight: "bold")[#sender-name]\\
          EPFL Valais Wallis\\ Industrie, 17\\ CH--1951 Sion\\
          #linebreak()
          +41 21 693 3516\\
          +41 79 593 6192\\
          #text(font: ("Helvetica Neue", "Courier", "monospace"))[francois.marechal\@epfl.ch]\\
          #text(font: ("Helvetica Neue", "Courier", "monospace"))[http://people.epfl.ch/francois.marechal]
        ],
        align(top + right)[
          #box[
            #line(start: (0pt, 0pt), end: (0pt, 44pt), stroke: 0.3pt)
            #h(6pt)
            #counter(page).display()
          ]
        ],
      )
    ]
  },
)

// Body gets the LaTeX narrowmargins text block: left edge at
// 1in + 13.4mm from the paper edge, i.e. 19.4mm into the 20mm page margin.
#show: pad.with(left: 19.4mm, right: 0.0mm)

// ------------------------------------------------------------------
// Recipient block (right-hand window area) and date
// ------------------------------------------------------------------
$if(address)$
#align(right)[
  #box(width: 68mm)[
$for(address)$
    #text(size: 10.5pt)[$address$]#linebreak()
$endfor$
$if(date)$
    #v(8pt)
    Sion, $date$
$else$
    #v(8pt)
    #context[Sion, #datetime.today().display("[day] [month repr:long] [year]")]
$endif$
  ]
]
#v(1em)
$else$
$if(date)$
#align(right)[Sion, $date$]
$else$
#context[#align(right)[Sion, #datetime.today().display("[day] [month repr:long] [year]")]]
$endif$
#v(1em)
$endif$

// ------------------------------------------------------------------
// Subject line, opening, body, closing
// ------------------------------------------------------------------
$if(subject)$
#v(0.3em)
Conc. : #text(weight: "bold")[$subject$]
#v(1.2em)
$endif$

$if(opening)$
#text(size: 11pt)[$opening$,]
#v(0.5em)
$endif$

$body$

$if(closing)$
#v(1em)
#text(size: 11pt)[$closing$]
#v(3em)
$if(signature)$$signature$$else$#sender-name$endif$
$endif$
