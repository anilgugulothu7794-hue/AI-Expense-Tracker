import React, { useEffect, useState } from "react";
import api from "./api";

const categories = ["Food","Travel","Shopping","Bills","Entertainment","Education","Healthcare","Other"];

function Auth({ onLogin }) {
  const [register, setRegister] = useState(false);
  const [form, setForm] = useState({name:"", email:"", password:""});
  const [msg, setMsg] = useState("");

  const submit = async e => {
    e.preventDefault();
    try {
      if (register) {
        await api.post("/auth/register", form);
        setMsg("Registered successfully. Please login.");
        setRegister(false);
      } else {
        const r = await api.post("/auth/login", form);
        localStorage.setItem("token", r.data.token);
        localStorage.setItem("user", JSON.stringify(r.data.user));
        onLogin(r.data.user);
      }
    } catch (err) {
      setMsg(err.response?.data?.error || "Request failed");
    }
  };

  return <div className="auth">
    <div className="card">
      <h1>💰 Finance AI</h1>
      <h2>{register ? "Create Account" : "Login"}</h2>
      <form onSubmit={submit}>
        {register && <input placeholder="Name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required />}
        <input type="email" placeholder="Email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} required />
        <input type="password" placeholder="Password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})} required />
        <button>{register ? "Register" : "Login"}</button>
      </form>
      <p>{msg}</p>
      <button className="secondary" onClick={()=>setRegister(!register)}>
        {register ? "Already have an account?" : "Create new account"}
      </button>
    </div>
  </div>
}

function Dashboard({user, logout}) {
  const [transactions, setTransactions] = useState([]);
  const [form, setForm] = useState({
    amount:"", type:"expense", category:"Food", description:"",
    payment_method:"UPI", date:new Date().toISOString().slice(0,10)
  });
  const [nl, setNl] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [insight, setInsight] = useState("");

  const load = async () => {
    const r = await api.get("/transactions");
    setTransactions(r.data);
    const p = await api.get("/ai/prediction");
    setPrediction(p.data.prediction);
  };

  useEffect(()=>{load()},[]);

  const addTransaction = async e => {
    e.preventDefault();
    await api.post("/transactions", {...form, amount:Number(form.amount)});
    setForm({...form, amount:"", description:""});
    load();
  };

  const remove = async id => {
    await api.delete(`/transactions/${id}`);
    load();
  };

  const parseNL = async () => {
    const r = await api.post("/ai/parse", {text:nl});
    setInsight(`AI extracted: Amount ₹${r.data.amount ?? "?"}, Category ${r.data.category}, Date ${r.data.date}`);
    if (r.data.amount) setForm({...form, amount:r.data.amount, category:r.data.category, date:r.data.date, description:nl});
  };

  const income = transactions.filter(x=>x.type==="income").reduce((a,x)=>a+x.amount,0);
  const expense = transactions.filter(x=>x.type==="expense").reduce((a,x)=>a+x.amount,0);

  return <div>
    <header><b>💰 AI Personal Finance</b><span>Hi, {user.name} <button onClick={logout}>Logout</button></span></header>
    <main>
      <div className="grid stats">
        <div className="card"><small>Income</small><h2>₹{income.toFixed(2)}</h2></div>
        <div className="card"><small>Expenses</small><h2>₹{expense.toFixed(2)}</h2></div>
        <div className="card"><small>Savings</small><h2>₹{(income-expense).toFixed(2)}</h2></div>
        <div className="card"><small>Predicted Next Month</small><h2>₹{prediction ?? "N/A"}</h2></div>
      </div>

      <div className="grid">
        <section className="card">
          <h2>Add Transaction</h2>
          <form onSubmit={addTransaction}>
            <input type="number" step="0.01" placeholder="Amount" value={form.amount} onChange={e=>setForm({...form,amount:e.target.value})} required />
            <select value={form.type} onChange={e=>setForm({...form,type:e.target.value})}>
              <option value="expense">Expense</option><option value="income">Income</option>
            </select>
            <select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}>
              {categories.map(c=><option key={c}>{c}</option>)}
            </select>
            <input placeholder="Description" value={form.description} onChange={e=>setForm({...form,description:e.target.value})} />
            <select value={form.payment_method} onChange={e=>setForm({...form,payment_method:e.target.value})}>
              <option>UPI</option><option>Cash</option><option>Card</option><option>Bank</option><option>Other</option>
            </select>
            <input type="date" value={form.date} onChange={e=>setForm({...form,date:e.target.value})} />
            <button>Add Transaction</button>
          </form>
        </section>

        <section className="card">
          <h2>🤖 Natural Language Entry</h2>
          <p>Example: “I spent 500 on Zomato yesterday”</p>
          <textarea value={nl} onChange={e=>setNl(e.target.value)} placeholder="Describe your expense..." />
          <button onClick={parseNL}>Analyze with AI</button>
          {insight && <p className="success">{insight}</p>}
        </section>
      </div>

      <section className="card">
        <h2>Recent Transactions</h2>
        <table>
          <thead><tr><th>Date</th><th>Type</th><th>Category</th><th>Amount</th><th>Description</th><th></th></tr></thead>
          <tbody>
            {transactions.map(t=><tr key={t.id}>
              <td>{t.date}</td><td>{t.type}</td><td>{t.category}</td>
              <td>₹{t.amount.toFixed(2)}</td><td>{t.description}</td>
              <td><button className="danger" onClick={()=>remove(t.id)}>Delete</button></td>
            </tr>)}
          </tbody>
        </table>
      </section>
    </main>
  </div>
}

export default function App() {
  const [user,setUser] = useState(()=>JSON.parse(localStorage.getItem("user") || "null"));
  const logout=()=>{localStorage.clear();setUser(null)};
  return user ? <Dashboard user={user} logout={logout}/> : <Auth onLogin={setUser}/>;
}
