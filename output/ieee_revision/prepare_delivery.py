from pathlib import Path
import re,json,csv,hashlib,collections
from pypdf import PdfReader
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
tex=(OUT/'main.tex').read_text(encoding='utf-8')
keys=re.findall(r'\\bibitem\{([^}]+)\}',tex)
citations=[k for c in re.findall(r'\\cite\{([^}]+)\}',tex) for k in c.split(',')]
bibkeys=re.findall(r'@\w+\{([^,]+),',(OUT/'references.bib').read_text())
labels=re.findall(r'\\label\{([^}]+)\}',tex)
refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',tex)
needed=re.findall(r'\\needed\{([^}]+)\}',tex)
title=re.search(r'\\title\{([^}]+)\}',tex).group(1)
body=tex.split('\\begin{abstract}')[1].split('\\begin{thebibliography}')[0]
body=re.sub(r'(?m)^%.*','',body)
body=re.sub(r'\\label\{[^}]+\}','',body)
tables=[
'''TABLE I. Current Generation Defaults in the Inspected Source

| Setting | Gemini | Groq analysis | Groq reasoning |
|---|---:|---:|---:|
| Temperature | 0.1 | 0.6 | 1.0 |
| Top-p | 0.95 | 0.95 | 1.0 |
| Output token cap | 8192 | 4096 | 4096 |

Model identifiers: `gemini-2.5-flash`; `qwen/qwen3.8-27b`; `openai/gpt-oss-120b`. Groq reasoning settings were default and medium, respectively. The analysis identifier was environment-overridable.''',
'''TABLE II. Saved Stage Timings in Seconds Across 30 Images

| Stage | Mean ± SD | Median | IQR |
|---|---:|---:|---:|
| OCR | 32.63 ± 18.51 | 18.42 | 36.37 |
| Cleaning | 0.000 ± 0.000 | 0.000 | 0.000 |
| Cascade | 14.77 ± 4.77 | 15.07 | 7.63 |
| Measured-stage sum | 47.40 ± 19.83 | 35.86 | 37.01 |

SD: sample standard deviation; IQR: interquartile range. Recorded cleaning zeros reflect storage precision. The sum is not user-perceived elapsed time.''',
'''TABLE III. English Readability Scores: Mean and Sample SD

| Metric | OCR baseline | Output | Paired change |
|---|---:|---:|---:|
| FKGL | 13.29 ± 0.74 | 9.74 ± 0.75 | −3.55 ± 0.93 |
| FRES | 24.30 ± 4.42 | 47.37 ± 5.11 | 23.07 ± 5.77 |''',
'''TABLE IV. Recorded Mocked Routing Outcomes

| Scenario | Outcome |
|---|---|
| Nominal response | Gemini |
| Gemini 503 | Groq analysis |
| Gemini 429 | Groq analysis |
| Gemini timeout | Groq analysis |
| Gemini invalid JSON | Groq analysis |
| Gemini 503; analysis 404 | Groq reasoning |
| Gemini 503; analysis 429 | Groq reasoning |
| Gemini 500; analysis 500 | Groq reasoning |
| All routes return errors | HTTP 500 |''']
table_i=iter(tables)
body=re.sub(r'\\begin\{table\}.*?\\end\{table\}',lambda m:next(table_i),body,flags=re.S)
diagram='''```text
PDF extraction or English image recognition
                    ↓
Cleaning → Sufficiency check → Context hints
                    ↓
Gemini → Groq analysis → Groq reasoning
       (advance on service/parsing error)
                    ↓
JSON defaults → Range checks → Grounding
                    ↓
Initial condition flag: regenerate once and repeat checks
                    ↓
Return current output, flags, and retry count
```

Fig. 1. Production processing order. The saved image-measurement harness applied validation once and did not execute the orchestrator's retry loop.'''
body=re.sub(r'\\begin\{figure\}.*?\\end\{figure\}',lambda m:diagram,body,flags=re.S)
equations=iter(['T_sum = T_OCR + T_clean + T_cascade. (1)','FKGL = 0.39(W/S) + 11.8(Y/W) − 15.59. (2)','FRES = 206.835 − 1.015(W/S) − 84.6(Y/W). (3)'])
body=re.sub(r'\\begin\{equation\}.*?\\end\{equation\}',lambda m:'\n'+next(equations)+'\n',body,flags=re.S)
reference_map=dict(zip(labels,['I','1','II','III','IV'])) if False else {'tab:settings':'I','fig:architecture':'1','eq:timing':'(1)','eq:fkgl':'(2)','eq:fres':'(3)','tab:latency':'II','tab:readability':'III','tab:routing':'IV'}
def clean(s):
    s=re.sub(r'\\cite\{([^}]+)\}',lambda m:', '.join('['+str(keys.index(k)+1)+']' for k in m.group(1).split(',')),s)
    s=re.sub(r'\\(?:eqref|ref)\{([^}]+)\}',lambda m:reference_map[m.group(1)],s)
    s=re.sub(r'\\needed\{([^}]+)\}',r'**[DATA NEEDED: \1]**',s)
    s=re.sub(r'\\texttt\{([^}]+)\}',lambda m:'`'+m.group(1).replace('\\_','_')+'`',s)
    s=re.sub(r'\\(?:textbf|emph)\{([^}]+)\}',r'\1',s)
    s=re.sub(r'\\url\{([^}]+)\}',r'\1',s)
    s=s.replace('\\%','%').replace('\\times','×').replace('\\pm','±').replace('~',' ')
    s=re.sub(r'\^\{([^}]+)\}',r'^\1',s)
    s=s.replace('$','').replace('\\_','_').replace('``','“').replace("''",'”')
    return s
sec=[0,0]
def section(m):
    sec[0]+=1;sec[1]=0
    return '\n## '+['I','II','III','IV','V','VI','VII'][sec[0]-1]+'. '+m.group(1)+'\n'
def headings(s):
    parts=re.split(r'(\\section\{[^}]+\}|\\subsection\{[^}]+\})',s)
    for j,p in enumerate(parts):
        if p.startswith('\\section'):
            parts[j]=section(re.match(r'\\section\{([^}]+)\}',p))
        elif p.startswith('\\subsection'):
            sec[1]+=1;parts[j]='\n### '+chr(64+sec[1])+'. '+re.match(r'\\subsection\{([^}]+)\}',p).group(1)+'\n'
    return ''.join(parts)
body=headings(body)
body=body.replace('\\end{abstract}','\n\n**Index Terms—**').replace('\\begin{IEEEkeywords}','').replace('\\end{IEEEkeywords}','')
body=body.replace('\\noindent','').replace('\\begin{enumerate}','').replace('\\end{enumerate}','')
body=re.sub(r'\\item ', '1. ',body)
body=clean(body)
# Preserve fenced plain-text diagram after typographic quotation normalization.
body=body.replace('“`text','```text').replace('“`','```')
bib=tex.split('\\begin{thebibliography}{8}')[1].split('\\end{thebibliography}')[0]
bib=clean(re.sub(r'\\bibitem\{([^}]+)\}',lambda m:'\n['+str(keys.index(m.group(1))+1)+'] ',bib))
preview='# '+title+'\n\nLogeshwar K S, Manikandan R, MohanKumar V, Naveenkumar T M, and Swathi K\n\n**[DATA NEEDED: confirmed affiliation and corresponding contact]**\n\n**Abstract—**'+body.strip()+'\n\n## References\n'+bib+'\n'
(OUT/'paper_preview.md').write_text(preview,encoding='utf-8')
# Optional source using the supplied .bib through the standard BibTeX workflow.
external=tex[:tex.index('% Inline bibliography')]+ '\\bibliographystyle{IEEEtran}\n\\bibliography{references}\n\\end{document}\n'
(OUT/'main_bibtex.tex').write_text(external,encoding='utf-8')
(OUT/'placeholders.md').write_text('# Information needed before submission\n\n'+ '\n'.join(f'{i+1}. [DATA NEEDED: {s}]' for i,s in enumerate(dict.fromkeys(needed)))+'\n\n## Citation issues removed from the paper\n\nNo [VERIFY CITATION] items remain in the retained bibliography. Do not restore these original entries without checking them:\n\n- [VERIFY CITATION: original reference 2, Bitterman title/venue/DOI combination]\n- [VERIFY CITATION: original reference 21, Dash medical article and unrelated DOI]\n- [VERIFY CITATION: original reference 26, dataset metadata, license, release and DOI]\n- [VERIFY CITATION: original reference 28, original Flesch article if reinstated]\n- [VERIFY CITATION: original reference 29, primary Wilcoxon article if reinstated]\n\nThe original Tu entry has an identified correction documented in the audit; it was removed because it is not needed for the revised scope. Names are retained as supplied, pending author approval. The target is general IEEE conference format; apply venue-specific instructions before submission.\n',encoding='utf-8')
abstract=clean(re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}',tex,re.S).group(1))
prose=body
prose=re.sub(r'(?m)^#{1,3}.*$','',prose)
prose=re.sub(r'(?m)^TABLE [IVX]+\..*$','',prose)
prose=re.sub(r'Table [IVX]+','Table',prose)
first=['we','our','us','I','my','group','project']
negative=['fails','failure','poor','bad','worst','weak','unfortunately','drawback','flaw','useless','problem with our','could not','unable to','not good enough','lacks']
ai=['delve into','in the realm of','it is important to note','plays a crucial role',"in today’s fast-paced world",'tapestry','landscape of','leverage','unlock','game-changer','cutting-edge','robust','seamless','comprehensive','furthermore','moreover','in conclusion']
hits=lambda words:{w:len(re.findall(r'\b'+re.escape(w)+r'\b',prose,re.I)) for w in words if re.search(r'\b'+re.escape(w)+r'\b',prose,re.I)}
qc={'abstract_words':len(abstract.split()),'first_person_or_restricted_words':hits(first),'negative_words':hits(negative),'ai_phrases':hits(ai),'citations_in_first_appearance_order':list(dict.fromkeys(citations)),'bibliography_order':keys,'bib_file_keys':bibkeys,'unused_bibliography':sorted(set(keys)-set(citations)),'missing_bibliography':sorted(set(citations)-set(keys)),'unreferenced_labels':sorted(set(labels)-set(refs)),'missing_labels':sorted(set(refs)-set(labels)),'placeholders':len(set(needed))}
source=' '.join(p.extract_text() for p in PdfReader(r'C:\Users\navee\Downloads\medexplain-2.pdf').pages)
normalize=lambda s:' '.join(re.findall(r'[a-z]+',s.lower()))
sentences=[s.strip() for s in re.split(r'(?<=[.!?])\s+',prose) if len(s.split())>=12 and not s.strip().startswith(('|','[','```'))]
qc['long_sentences_verbatim_in_original']=[s for s in sentences if normalize(s) and normalize(s) in normalize(source)]
(OUT/'qc_results.json').write_text(json.dumps(qc,indent=2),encoding='utf-8')
print(json.dumps(qc,indent=2))
