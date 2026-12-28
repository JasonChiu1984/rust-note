import { EditorView, basicSetup } from "codemirror"
import { python } from "@codemirror/lang-python"
import { go } from "@codemirror/lang-go"
import { rust } from "@codemirror/lang-rust"
import { sql } from "@codemirror/lang-sql"
import { oneDark } from "@codemirror/theme-one-dark"
window.makeBuffer=(parent,lang,doc,changed)=>{
 const grammar={py:python,go,rs:rust,sql}[lang]
 const view=new EditorView({parent,doc,extensions:[
   basicSetup,oneDark,grammar?grammar():[],
   EditorView.contentAttributes.of({"aria-label":"程式碼","spellcheck":"false","autocorrect":"off","autocapitalize":"off"}),
   EditorView.updateListener.of(u=>{if(u.docChanged)changed(u.state.doc.toString())})
 ]})
 return {
   read:()=>view.state.doc.toString(),
   replace:insert=>view.dispatch({changes:{from:0,to:view.state.doc.length,insert},selection:{anchor:0},scrollIntoView:true}),
   jump:n=>{
     const line=view.state.doc.line(Math.max(1,Math.min(n,view.state.doc.lines)))
     view.dispatch({selection:{anchor:line.from,head:line.to},scrollIntoView:true})
     view.focus()
   },
   destroy:()=>view.destroy()
 }
}
