import React, { useState } from "react"; 
import axios from "axios"; 
 
function App() { 
  const [query, setQuery] = useState(""); 
  const [messages, setMessages] = useState([]); 
 
  const sendMessage = async () => { 
    const res = await axios.post( 
      "http://localhost:8000/chat?query=" + query 
    ); 
 
    setMessages([ 
      ...messages, 
      { user: query, bot: res.data.response } 
    ]); 
 
    setQuery(""); 
  }; 
 
  return ( 
    <div style={{ padding: "20px" }}> 
      <h2>AI Chatbot</h2> 
 
      {messages.map((msg, i) => ( 
        <div key={i}> 
          <p><b>You:</b> {msg.user}</p> 
          <p><b>Bot:</b> {msg.bot}</p> 
        </div> 
      ))} 
 
      <input 
        value={query} 
        onChange={(e) => setQuery(e.target.value)} 
      /> 
      <button onClick={sendMessage}>Send</button> 
    </div> 
  ); 
} 
 
export default App; 
