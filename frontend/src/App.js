import React, { useEffect, useState } from "react";

export default function App(){
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");

  async function fetchMessages(){
    const res = await fetch("/api/messages");
    const data = await res.json();
    setMsgs(data);
  }

  useEffect(()=>{ fetchMessages(); }, []);

  async function post(){
    if(!text) return;
    await fetch("/api/messages", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ text })
    });
    setText("");
    fetchMessages();
  }

  return (
    <div style={{ fontFamily: "sans-serif", padding: 24 }}>
      <h1>Fullstack Demo</h1>
      <div>
        <input style={{width:400}} value={text} onChange={e=>setText(e.target.value)} placeholder="Write a message" />
        <button onClick={post}>Send</button>
      </div>

      <h2>Messages</h2>
      <ul>
        {msgs.map(m => (
          <li key={m.id}><strong>{new Date(m.created_at).toLocaleString()}:</strong> {m.text}</li>
        ))}
      </ul>
    </div>
  );
}