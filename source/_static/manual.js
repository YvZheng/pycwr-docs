document.addEventListener('DOMContentLoaded', () => {
  const en = document.documentElement.lang === 'en'
  const language = document.querySelector('.switch')
  const translatedPage = language.href
  function syncLink() {
    const anchor = location.hash
    language.href = translatedPage + (anchor.startsWith('#pycwr.') ? anchor : '')
  }
  syncLink()
  window.addEventListener('hashchange', syncLink)

  document.querySelector('#mode').onclick = () => {
    const theme = document.body.dataset.theme
    const dark = theme === 'dark' || (theme === 'auto' && matchMedia('(prefers-color-scheme: dark)').matches)
    document.body.dataset.theme = dark ? 'light' : 'dark'
    try { localStorage.setItem('theme', document.body.dataset.theme) } catch {}
  }
  const drawer = document.querySelector('#drawer')
  document.querySelector('#menu').onclick = () => drawer.showModal()
  document.querySelectorAll('dialog').forEach(d => {
    d.querySelector('.close').onclick = () => d.close()
    d.addEventListener('click', e => { if (e.target === d || e.target.closest('a')) d.close() })
  })
  const current = document.querySelector('.chapters [aria-current]')
  if (current) {
    const pane = current.closest('.chapters')
    if (current.offsetTop + current.offsetHeight > pane.clientHeight) {
      pane.scrollTop = current.offsetTop - pane.clientHeight / 2
    }
  }

  // Search is local and lazy, including when an archived manual is opened offline.
  const search = document.querySelector('#lookup')
  const field = search.querySelector('input')
  const list = search.querySelector('#results')
  const find = document.querySelector('.find')
  const starts = ['quickstart', 'installation', 'gallery', 'cases/volume', 'api/index', 'glossary']
  let index
  function prepare() {
    const headings = new Map()
    index = window.manualIndex.map(([doc, id, title, text, aliases]) => {
      const slug = doc.replace(/^en\//, '')
      const api = id.startsWith('pycwr.')
      const top = !api && !headings.has(doc)
      if (top) headings.set(doc, title)
      return {doc, slug, id, title, api, aliases, top, name: title.toLowerCase(), text: text.split('\n')[0],
              content: text.toLowerCase()}
    })
    for (const entry of index) entry.section = headings.get(entry.doc)
    render()
  }
  function render() {
    if (!index) return
    const query = field.value.trim()
    const q = query.toLowerCase()
    const word = /^[a-z0-9]+$/.test(q) && new RegExp('(^|[^a-z0-9])' + q + '([^a-z0-9]|$)')
    function score({slug, api, top, title, name, aliases, content}) {
      if (!q) return top && starts.includes(slug) ? starts.length - starts.indexOf(slug) : 0
      // Some readers expose distinct methods that differ only in case.
      if (api && (title === query || aliases?.includes(query))) return 24
      if (top && slug === 'cases/' + q) return 23
      if (top && slug === 'api/readers/' + q) return 22
      if (name === q || aliases?.some(a => a.toLowerCase() === q)) return 21
      if (api && (title.endsWith('.' + query) || aliases?.some(a => a.endsWith('.' + query)))) return 20
      if (api && (name.endsWith('.' + q) || aliases?.some(a => a.toLowerCase().endsWith('.' + q)))) return 19
      if (word && word.test(name)) return top ? 16 : api ? 10 : 13
      if (word && word.test(content)) return top && slug.startsWith('cases/') ? 14 : api ? 5 : 8
      if (word && q.length <= 3) return 0
      if (name.includes(q)) return name.startsWith(q) ? 13 : 11
      if (aliases?.some(a => a.toLowerCase().includes(q))) return 10
      return content.includes(q) ? 3 : 0
    }
    const matches = index.map(item => ({item, rank: score(item)})).filter(x => x.rank)
      .sort((a, b) => b.rank - a.rank)
    list.replaceChildren()
    for (const {item} of matches.slice(0, 40)) {
      const {doc, id, title, section, top, text, api} = item
      const link = document.createElement('a')
      link.href = search.dataset.base + doc + '.html#' + id
      const label = document.createElement('strong')
      label.textContent = api ? title.split('.').slice(-2).join('.') : title
      if (!top) {
        const crumb = document.createElement('small')
        crumb.textContent = api ? section + ' · ' + title.substring(0, title.lastIndexOf('.')) : section
        link.append(crumb)
      }
      link.append(label)
      if (q && text) {
        const start = Math.max(0, text.toLowerCase().indexOf(q) - 24)
        const end = start + (en ? 125 : 70)
        link.append((start ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : ''))
      }
      list.append(link)
    }
    if (!matches.length) list.textContent = en ? 'No matches' : '未找到匹配的内容'
    search.scrollTop = 0
  }
  field.oninput = render
  find.onclick = () => {
    search.showModal()
    field.select()
    if (index) return render()
    const script = document.createElement('script')
    script.src = search.dataset.url
    script.onload = prepare
    script.onerror = () => list.textContent = en ? 'Search unavailable' : '搜索索引无法加载'
    document.head.append(script)
  }
  if (document.querySelector('#search-results') && !new URLSearchParams(location.search).get('q')) find.click()
  document.addEventListener('keydown', e => {
    if (e.isComposing) return
    if (search.open) {
      if (e.key === 'Enter' && e.target === field) list.querySelector('a')?.click()
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault()
        const items = [field, ...list.querySelectorAll('a')]
        items[(items.indexOf(e.target) + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length].focus()
      }
    } else if (!drawer.open && (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'))
               && !e.target.matches('input,textarea,[contenteditable]')) {
      e.preventDefault()
      find.click()
    }
  })

  function copyButton(pre) {
    const button = document.createElement('button')
    button.className = 'copy'
    button.setAttribute('aria-label', en ? 'Copy code' : '复制代码')
    const icon = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 6V3H4v13h2"/></svg>'
    button.innerHTML = icon
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(pre.innerText.trimEnd())
        button.textContent = '✓'
      } catch {
        const range = document.createRange()
        range.selectNodeContents(pre)
        getSelection().removeAllRanges()
        getSelection().addRange(range)
        button.textContent = document.execCommand('copy') ? '✓' : 'Ctrl+C'
      }
      setTimeout(() => { button.innerHTML = icon }, 1800)
    }
    return button
  }
  const command = document.querySelector('.command')
  if (command) command.after(copyButton(command))
  for (const pre of document.querySelectorAll('.highlight pre')) {
    const bar = document.createElement('div')
    bar.className = 'code-bar'
    const lang = pre.closest('[class^="highlight-"]')?.className.match(/highlight-([\w+-]+)/)?.[1]
    const name = {python: 'Python', bash: 'Shell', shell: 'Shell', powershell: 'PowerShell', json: 'JSON'}
    bar.textContent = name[lang] || (en ? 'Text' : '文本')
    bar.append(copyButton(pre))
    pre.before(bar)
  }

  // Keep the full signature in the document, even with JavaScript disabled.
  for (const sig of document.querySelectorAll('dt.sig')) {
    const params = sig.querySelectorAll(':scope > .sig-param')
    for (const param of params) {
      const comma = param.nextSibling
      if (comma?.nodeType === Node.TEXT_NODE && comma.data.startsWith(',')) {
        param.append(',')
        comma.deleteData(0, 1)
      }
    }
    if (params.length < 12 && sig.textContent.length < 240) continue
    const last = sig.querySelectorAll(':scope > .sig-paren')[1]
    if (!last || !params[2]) continue
    const more = document.createElement('span')
    const dots = document.createElement('span')
    dots.textContent = ' …'
    while (params[2].nextSibling && params[2].nextSibling !== last) more.append(params[2].nextSibling)
    params[2].after(dots, more)
    const toggle = document.createElement('button')
    toggle.className = 'signature-toggle'
    function expand(open) {
      more.hidden = !open
      dots.hidden = open
      toggle.setAttribute('aria-expanded', String(open))
      toggle.textContent = open ? (en ? 'Collapse signature' : '收起签名')
        : (en ? 'Show full signature' : '展开完整签名')
    }
    toggle.onclick = () => {
      expand(more.hidden)
      if (sig.getBoundingClientRect().top < 70) sig.scrollIntoView()
    }
    sig.append(toggle)
    expand(false)
  }
  const tables = document.querySelectorAll('.table-wrapper')
  if (tables.length && 'ResizeObserver' in window) {
    const observe = new ResizeObserver(entries => {
      for (const {target} of entries) {
        const wide = target.scrollWidth > target.clientWidth + 1
        target.previousElementSibling.hidden = !wide
        if (wide) target.setAttribute('tabindex', '0')
        else target.removeAttribute('tabindex')
      }
    })
    for (const table of tables) {
      const tip = document.createElement('div')
      tip.className = 'table-tip'
      tip.hidden = true
      tip.textContent = en ? 'Scroll horizontally to see all columns' : '横向滚动查看全部列'
      table.before(tip)
      observe.observe(table)
    }
  }
  for (const link of document.querySelectorAll('figure a.image-reference')) {
    const original = document.createElement('a')
    original.className = 'original'
    original.href = link.href
    original.textContent = en ? 'View full size' : '查看原图'
    original.setAttribute('aria-label', original.textContent + ' · ' + link.querySelector('img').alt)
    link.closest('figure').querySelector('figcaption')?.append(original)
  }
})
