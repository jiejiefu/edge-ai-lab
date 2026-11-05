-- Split the bilingual series into Chinese and English blocks.
--
-- The Markdown sources keep both languages in one file: a Chinese paragraph is
-- followed by its English translation, a Chinese table by an English table, and
-- a heading carries both languages on one line. This filter tags each piece so
-- the stylesheet can show one language at a time. Shared material (math, code,
-- images, references) is left untagged and therefore appears in both views.

local function counts(s)
  local cjk, latin = 0, 0
  for _, cp in utf8.codes(s) do
    if (cp >= 0x3400 and cp <= 0x4DBF) or
       (cp >= 0x4E00 and cp <= 0x9FFF) or
       (cp >= 0xF900 and cp <= 0xFAFF) then
      cjk = cjk + 1
    elseif (cp >= 0x41 and cp <= 0x5A) or (cp >= 0x61 and cp <= 0x7A) then
      latin = latin + 1
    end
  end
  return cjk, latin
end

local function classify(s)
  local cjk, latin = counts(s)
  if cjk == 0 and latin == 0 then return nil end
  if cjk >= 4 and latin <= cjk * 1.5 then return "zh" end
  if latin >= 12 and cjk <= latin * 0.15 then return "en" end
  return nil
end

-- Paragraphs and headings are often shorter than the thresholds above (a
-- Chinese paragraph can be two characters plus a symbol), so use a looser
-- classifier for them. The English threshold stays high enough that a stray
-- acronym in a Chinese sentence does not flip the block to English.
local function classify_text(s)
  local cjk, latin = counts(s)
  if cjk == 0 and latin == 0 then return nil end
  if cjk > 0 and latin <= cjk * 3 then return "zh" end
  if latin >= 6 and cjk <= latin * 0.15 then return "en" end
  return nil
end

local function attr(class)
  return pandoc.Attr("", {class})
end

local function wrap(blocks, class)
  return pandoc.Div(blocks, attr(class))
end

-- Strip inline math/code before deciding which language a heading fragment is
-- written in. A Chinese heading often contains a formula such as
-- "$2S_\omega/f_s$"; counting the Latin letters inside that math would make the
-- fragment look English and split the heading in the wrong place.
local function strip_math(inlines)
  local out = {}
  for _, inline in ipairs(inlines) do
    if inline.t == "Math" or inline.t == "Code" or inline.t == "RawInline" then
      -- dropped
    elseif inline.t == "Span" or inline.t == "Emph" or inline.t == "Strong"
        or inline.t == "Strikeout" or inline.t == "Superscript"
        or inline.t == "Subscript" or inline.t == "SmallCaps" then
      out[#out + 1] = pandoc.Span(strip_math(inline.content))
    elseif inline.t == "Quoted" then
      out[#out + 1] = pandoc.Span(strip_math(inline.content[2] or {}))
    elseif inline.t == "Link" then
      out[#out + 1] = pandoc.Span(strip_math(inline.content or {}))
    elseif inline.t == "Image" then
      out[#out + 1] = pandoc.Span(strip_math(inline.caption or {}))
    else
      out[#out + 1] = inline
    end
  end
  return out
end

local function text_outside_math(inlines)
  return pandoc.utils.stringify(strip_math(inlines))
end

local function side_lang(s)
  local cjk, latin = counts(s)
  if cjk > 0 then return "zh" end
  if latin >= 3 then return "en" end
  return nil
end

-- Split a heading's inline list at the space that separates the two languages.
-- Level-2+ headings are Chinese-first; level-1 headings are English-first. For a
-- Chinese-first heading, take the first Chinese-to-English boundary so an
-- acronym at the start ("STFT 的數學定義 ...") is not mistaken for the English
-- half. For an English-first heading, take the last English-to-Chinese boundary
-- so "Theory & Background 理論背景" is not cut after "Theory".
local function split_inlines(inlines)
  local candidates = {}
  for i, inline in ipairs(inlines) do
    if inline.t == "Space" then
      local left, right = {}, {}
      for j = 1, i - 1 do left[#left + 1] = inlines[j] end
      for j = i + 1, #inlines do right[#right + 1] = inlines[j] end
      local ls, rs = text_outside_math(left), text_outside_math(right)
      local lc, rc = side_lang(ls), side_lang(rs)
      if lc and rc and lc ~= rc then
        candidates[#candidates + 1] = {
          left = left, right = right, lc = lc, rc = rc, llen = #ls, rlen = #rs,
          -- In "中文 $math$ English" the math belongs to the Chinese side;
          -- splitting at the space before it would strip the formula from zh.
          skip_math = right[1] ~= nil and right[1].t == "Math",
        }
      end
    end
  end
  for _, cand in ipairs(candidates) do
    if cand.lc == "zh" and cand.rc == "en" and not cand.skip_math then
      return {
        pandoc.Span(cand.left, attr("lang-zh")),
        pandoc.Span(cand.right, attr("lang-en")),
      }
    end
  end
  local best = nil
  for _, cand in ipairs(candidates) do
    if cand.lc == "en" and cand.rc == "zh" and cand.llen >= 6 then
      best = cand
    end
  end
  if best then
    return {
      pandoc.Span(best.left, attr("lang-en")),
      pandoc.Span(best.right, attr("lang-zh")),
    }
  end
  return nil
end

local function classify_header(h)
  local txt = pandoc.utils.stringify(h)
  local cjk, latin = counts(txt)
  if cjk > 0 and latin > 0 then
    local split = split_inlines(h.content)
    if split then
      h.content = split
      return h
    end
  end
  local prose = text_outside_math(h.content)
  local c = classify_text(prose)
  if c then h.attr.classes:insert("lang-" .. c) end
  return h
end

-- A table is shared when its header cells are themselves bilingual (the README
-- index is written that way). Article tables have monolingual headers even when
-- the cells contain units or math, so this does not misfire on them.
local function table_is_shared(t)
  local ok, header = pcall(function() return pandoc.utils.stringify(t.head) end)
  if not ok or header == "" then return false end
  if not t.head.rows or #t.head.rows == 0 then return false end
  local both, cjk_only = 0, 0
  for _, cell in ipairs(t.head.rows[1].cells) do
    local s = pandoc.utils.stringify(cell)
    local cjk, latin = counts(s)
    if cjk > 0 and latin > 0 then both = both + 1
    elseif cjk > 0 then cjk_only = cjk_only + 1 end
  end
  return both >= 2 and cjk_only == 0
end

local function table_lang(t, context)
  if table_is_shared(t) then return nil end
  local header = pandoc.utils.stringify(t.head)
  local cjk = select(1, counts(header))
  if cjk > 0 then return "zh" end
  -- A numeric-only header such as "$M$ | $f_s'$ | 50 Hz" has Latin letters in
  -- math and units but no English word. Use the surrounding text's language.
  if header:find("%a%a%a") then return "en" end
  return context
end

local function normalize_math(tex)
  -- The Chinese and English versions of the same display formula usually differ
  -- only in the words inside \text{...}. Ignore those words when pairing them.
  tex = tex:gsub("\\text%s*{[^{}]*}", "\\text{}")
  tex = tex:gsub("%s+", " ")
  return tex
end

local function display_math_key(block)
  if block.t ~= "Para" then return nil end
  local prose = text_outside_math(block.content)
  local cjk, latin = counts(prose)
  if cjk > 0 or latin > 0 then return nil end
  local parts = {}
  for _, inline in ipairs(block.content) do
    if inline.t == "Math" and inline.mathtype == "DisplayMath" then
      parts[#parts + 1] = inline.text
    end
  end
  if #parts == 0 then return nil end
  local tex = table.concat(parts, "\n")
  local has_cjk = select(1, counts(tex)) > 0
  return normalize_math(tex), has_cjk
end

local function classify_list(list)
  local all_zh, all_en = true, true
  for _, item in ipairs(list.content) do
    local c = classify_text(pandoc.utils.stringify(item))
    if c ~= "zh" then all_zh = false end
    if c ~= "en" then all_en = false end
  end
  if all_zh then return wrap({list}, "lang-zh"), "zh" end
  if all_en then return wrap({list}, "lang-en"), "en" end

  local items = {}
  for _, item in ipairs(list.content) do
    items[#items + 1] = classify_blocks(item)
  end
  list.content = items
  return list, nil
end

local function classify_blockquote(q)
  -- A nav blockquote holds the Chinese line and the English line as two
  -- paragraphs; a solutions-link blockquote holds one. Tag the whole quote only
  -- when every paragraph is the same language, otherwise recurse so the two
  -- lines can be hidden independently.
  local all_zh, all_en = true, true
  for _, b in ipairs(q.content) do
    if b.t == "Para" then
      local c = classify_text(pandoc.utils.stringify(b))
      if c ~= "zh" then all_zh = false end
      if c ~= "en" then all_en = false end
    else
      all_zh, all_en = false, false
    end
  end
  if all_zh then return wrap({q}, "lang-zh"), "zh" end
  if all_en then return wrap({q}, "lang-en"), "en" end
  q.content = classify_blocks(q.content)
  return q, nil
end

local function classify_block(block, context)
  if block.t == "Para" then
    -- Display math is shared by both languages. Classify the prose only, so a
    -- paragraph containing just "$$...$$" stays visible in both views.
    local prose = text_outside_math(block.content)
    local c = classify_text(prose)
    if c then return wrap({block}, "lang-" .. c), c end
    return block, nil
  elseif block.t == "Header" then
    return classify_header(block), nil
  elseif block.t == "BulletList" or block.t == "OrderedList" then
    return classify_list(block)
  elseif block.t == "BlockQuote" then
    return classify_blockquote(block)
  elseif block.t == "Table" then
    local c = table_lang(block, context)
    if c then return wrap({block}, "lang-" .. c), c end
    return block, nil
  elseif block.t == "Div" then
    block.content = classify_blocks(block.content)
    return block, nil
  end
  return block, nil
end

function classify_blocks(blocks)
  local out = {}
  local in_refs = false
  local context = nil
  for _, block in ipairs(blocks) do
    if block.t == "Header" then
      local txt = pandoc.utils.stringify(block)
      if txt:find("參考文獻", 1, true) or txt:find("References", 1, true) then
        in_refs = true
      end
      context = nil
      out[#out + 1] = classify_header(block)
    elseif in_refs then
      -- References are shared: they are English-only but useful to both views.
      out[#out + 1] = block
    else
      -- Display math follows the prose around it: the Chinese formula belongs
      -- to the Chinese half, the English formula to the English half. This also
      -- removes the duplicate that arises when a translation repeats a formula.
      local key, has_cjk = display_math_key(block)
      if key and context then
        out[#out + 1] = wrap({block}, "lang-" .. context)
      elseif key and has_cjk then
        -- No prose yet, but the formula itself contains Chinese annotations.
        out[#out + 1] = wrap({block}, "lang-zh")
      else
        local newblock, lang = classify_block(block, context)
        out[#out + 1] = newblock
        if lang then context = lang end
      end
    end
  end
  return out
end

local function js_string(s)
  s = s or ""
  s = s:gsub("\\", "\\\\")
  s = s:gsub('"', '\\"')
  s = s:gsub("\n", "\\n")
  s = s:gsub("\r", "\\r")
  s = s:gsub("\t", "\\t")
  return '"' .. s .. '"'
end

function Pandoc(doc)
  doc.blocks = classify_blocks(doc.blocks)

  local title_zh = pandoc.utils.stringify(doc.meta.title_zh or doc.meta.title or "")
  local title_en = pandoc.utils.stringify(doc.meta.title_en or doc.meta.title_zh or doc.meta.title or "")

  table.insert(doc.blocks, 1, pandoc.RawBlock("html",
    '<button id="lang-toggle" type="button" aria-pressed="false" ' ..
    'aria-label="Switch to English">EN</button>'))

  -- A document with front-matter `title` gets a bilingual title pair here.
  -- The README has no front matter; its first body heading already serves as the
  -- title, so injecting another one would duplicate it.
  if doc.meta.title ~= nil then
    table.insert(doc.blocks, 2, pandoc.Header(1, pandoc.Str(title_zh),
      attr("series-title lang-zh")))
    table.insert(doc.blocks, 3, pandoc.Header(1, pandoc.Str(title_en),
      attr("series-title lang-en")))
  end

  table.insert(doc.blocks, pandoc.RawBlock("html",
    "<script>\n" ..
    "window.__TITLE_ZH__ = " .. js_string(title_zh) .. ";\n" ..
    "window.__TITLE_EN__ = " .. js_string(title_en) .. ";\n" ..
    "(function(){\n" ..
    "  var btn = document.getElementById('lang-toggle');\n" ..
    "  if (!btn) return;\n" ..
    "  function apply(lang) {\n" ..
    "    var en = lang === 'en';\n" ..
    "    document.documentElement.dataset.lang = en ? 'en' : 'zh';\n" ..
    "    document.documentElement.lang = en ? 'en' : 'zh-Hant';\n" ..
    "    try { localStorage.setItem('dsp-lang', en ? 'en' : 'zh'); } catch (e) {}\n" ..
    "    btn.textContent = en ? '中文' : 'EN';\n" ..
    "    btn.setAttribute('aria-pressed', en ? 'true' : 'false');\n" ..
    "    btn.setAttribute('aria-label', en ? 'Switch to Chinese' : 'Switch to English');\n" ..
    "    if (window.__TITLE_EN__) document.title = en ? window.__TITLE_EN__ : window.__TITLE_ZH__;\n" ..
    "    try {\n" ..
    "      var u = new URL(location.href);\n" ..
    "      if (en) u.searchParams.set('lang', 'en'); else u.searchParams.delete('lang');\n" ..
    "      history.replaceState(null, '', u);\n" ..
    "    } catch (e) {}\n" ..
    "  }\n" ..
    "  apply(document.documentElement.dataset.lang === 'en' ? 'en' : 'zh');\n" ..
    "  btn.addEventListener('click', function(){\n" ..
    "    apply(document.documentElement.dataset.lang === 'en' ? 'zh' : 'en');\n" ..
    "  });\n" ..
    "})();\n" ..
    "</script>"))

  return doc
end
