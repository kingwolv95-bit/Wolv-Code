"use client"
import React, { useState } from 'react'
import { streamChat } from '../services/api/chat.api'

export default function ChatPanel() {
  const [conversations] = useState(() => ([
    {id:'c-1', title:'Project: Agent Builder', last:'Fix failing CI', unread:2},
    {id:'c-2', title:'Data Pipeline Alerts', last:'Run completed', unread:0},
    {id:'c-3', title:'UI Console', last:'Review design changes', unread:1},
  ]))

  const [messages, setMessages] = useState<{role:string,content:string,ts?:number}[]>([
    {role:'assistant', content:'Welcome to AI Software Factory chat. Ask me about projects, workflows, or run a demo.', ts: Date.now()-60000}
  ])
  const [input, setInput] = useState('')
  const [stream, setStream] = useState('')
  const [model, setModel] = useState('gpt-demo-1')
  const models = ['gpt-demo-1','gpt-demo-2','llm-local']
  const [selectedConv, setSelectedConv] = useState(conversations[0])

  async function send() {
    if (!input.trim()) return
    const msg = { role: 'user', content: input, ts: Date.now() }
    setMessages((s) => [...s, msg])
    setInput('')
    setStream('')
    setMessages((s) => [...s, { role: 'assistant', content: 'Thinking...', ts: Date.now() }])
    try {
      let acc = ''
      await streamChat([msg], model, (chunk) => {
        acc += chunk
        setStream(acc)
      })
      const final = acc || `Echo (${model}): ${msg.content}`
      setMessages((s) => {
        const copy = [...s]
        for (let i = copy.length - 1; i >= 0; i--) {
          if (copy[i].role === 'assistant') { copy[i] = { role: 'assistant', content: final, ts: Date.now() }; break }
        }
        return copy
      })
      setStream('')
    } catch (err) {
      const mock = `Echo (${model}): ${msg.content}`
      setMessages((s) => {
        const copy = [...s]
        for (let i = copy.length - 1; i >= 0; i--) {
          if (copy[i].role === 'assistant') { copy[i] = { role: 'assistant', content: mock, ts: Date.now() }; break }
        }
        return copy
      })
    }
  }

  return (
    <div style={{minHeight:'100vh', padding:20, background:'#0b0f14', color:'#e6edf3'}}>
      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h2 style={{margin:0}}>Chat</h2>
        <div style={{opacity:0.9, fontSize:13}}>Active Model: <strong>{model}</strong></div>
      </div>

      <div style={{display:'grid', gridTemplateColumns:'260px 1fr 320px', gap:16, marginTop:12}}>
        {/* Conversations */}
        <div>
          <div style={{background:'#05121a', padding:8, borderRadius:8}}>
            <div style={{fontWeight:700, marginBottom:8}}>Conversations</div>
            <div style={{display:'flex', flexDirection:'column', gap:6}}>
              {conversations.map(c=> (
                <div key={c.id} onClick={()=>setSelectedConv(c)} style={{padding:10, borderRadius:6, cursor:'pointer', background: selectedConv?.id === c.id ? '#07232b' : 'transparent', display:'flex', justifyContent:'space-between', alignItems:'center'}}>
                  <div>
                    <div style={{fontWeight:700}}>{c.title}</div>
                    <div style={{fontSize:12, color:'#9fb0c8'}}>{c.last}</div>
                  </div>
                  {c.unread > 0 && <div style={{background:'#e06', color:'#fff', padding:'4px 8px', borderRadius:12, fontSize:12}}>{c.unread}</div>}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Chat area */}
        <div style={{display:'flex', flexDirection:'column', gap:8}}>
          <div style={{background:'#05121a', padding:12, borderRadius:8, minHeight:420, overflow:'auto'}}>
            {messages.map((m,i)=> (
              <div key={i} style={{marginBottom:10}}>
                <div style={{fontSize:12, color:'#9fb0c8'}}>{m.role} • {m.ts ? new Date(m.ts).toLocaleTimeString() : ''}</div>
                <div style={{color:'#dbeaf6', marginTop:4}}>{m.content}</div>
              </div>
            ))}
            {stream && <div style={{marginTop:8}}><div style={{fontSize:12, color:'#9fb0c8'}}>assistant (streaming):</div><div style={{color:'#dbeaf6'}}>{stream}</div></div>}
          </div>

          <div style={{display:'flex', gap:8}}>
            <select value={model} onChange={e=>setModel(e.target.value)} style={{width:180}}>
              {models.map(m=> <option key={m} value={m}>{m}</option>)}
            </select>
            <input value={input} onChange={e=>setInput(e.target.value)} placeholder="Type a message or /run workflow" style={{flex:1}} />
            <button onClick={send} style={{padding:'8px 12px'}}>Send</button>
          </div>
        </div>

        {/* Context panel */}
        <div>
          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <div style={{fontWeight:700}}>Conversation</div>
            <div style={{fontSize:13, color:'#dbeaf6', marginTop:8}}>{selectedConv?.title}</div>
            <div style={{fontSize:12, color:'#9fb0c8', marginTop:6}}>Last: {selectedConv?.last}</div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8, marginBottom:12}}>
            <div style={{fontWeight:700}}>Model Usage</div>
            <div style={{marginTop:8}}>
              <div style={{fontSize:13}}>Tokens this session: <strong>4,212</strong></div>
              <div style={{fontSize:13, marginTop:6}}>Estimated cost: <strong>$0.012</strong></div>
            </div>
          </div>

          <div style={{background:'#05121a', padding:12, borderRadius:8}}>
            <div style={{fontWeight:700}}>Quick Actions</div>
            <div style={{display:'flex', gap:8, marginTop:8}}>
              <button onClick={()=>alert('Created note for conversation')} className="ui-button--secondary">Add Note</button>
              <button onClick={()=>alert('Pinned conversation')} className="ui-button--secondary">Pin</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
