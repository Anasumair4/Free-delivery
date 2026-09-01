import React,{useEffect,useState} from "react";
import {Link,useNavigate} from "react-router-dom";
import api from "./api";
const money=n=>`₹${Number(n||0).toFixed(2)}`;
const ensure=(u,allowed)=>{if(!u)return false;return allowed.includes(u.role)||u.role==="admin"};
export function RestaurantDashboard(){
 const nav=useNavigate();const [user,setUser]=useState(null),[restaurant,setRestaurant]=useState(null),[products,setProducts]=useState([]),[orders,setOrders]=useState([]),[form,setForm]=useState({name:"",description:"",price:"",category:"",available:true}),[error,setError]=useState("");
 const load=()=>{api.get("/auth/me/").then(r=>setUser(r.data));api.get("/restaurant/me/").then(r=>setRestaurant(r.data)).catch(e=>setError(e.response?.data?.detail||"Restaurant access required"));api.get("/restaurant/products/").then(r=>setProducts(r.data)).catch(()=>{});api.get("/restaurant/orders/").then(r=>setOrders(r.data)).catch(()=>{})};
 useEffect(load,[]);
 if(error)return <div className="error">{error}<Link to="/">Back home</Link></div>;
 const add=async e=>{e.preventDefault();try{await api.post("/restaurant/products/",{name:form.name,description:form.description,price:form.price,available:form.available});setForm({name:"",description:"",price:"",category:"",available:true});load()}catch(x){setError(JSON.stringify(x.response?.data||"Unable to add product"))}};
 const remove=async id=>{await api.delete(`/restaurant/products/${id}/`);load()};
 const toggle=async p=>{await api.patch(`/restaurant/products/${p.id}/`,{available:!p.available});load()};
 const updateStatus=async(o,status)=>{try{await api.post(`/restaurant/orders/${o.id}/status/`,{status});load()}catch(x){setError(x.response?.data?.detail||"Status update failed")}};
 return <><div className="dash-head"><div><div className="pill">Restaurant dashboard</div><h1>{restaurant?.name||"My Restaurant"}</h1><p className="muted">{restaurant?.address}</p></div><button className="ghost" onClick={()=>nav("/")}>Customer site</button></div>
 <div className="stats"><Stat label="Products" value={products.length}/><Stat label="Open orders" value={orders.filter(o=>["placed","confirmed","preparing"].includes(o.status)).length}/><Stat label="Ready" value={orders.filter(o=>o.status==="ready").length}/><Stat label="Completed" value={orders.filter(o=>o.status==="delivered").length}/></div>
 <div className="two-col"><form className="panel" onSubmit={add}><h3>Add food</h3><input required placeholder="Food name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/><textarea placeholder="Description" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/><input required min="0" step="0.01" type="number" placeholder="Price" value={form.price} onChange={e=>setForm({...form,price:e.target.value})}/><label className="check"><input type="checkbox" checked={form.available} onChange={e=>setForm({...form,available:e.target.checked})}/> Available</label><button>Add food</button></form>
 <section className="panel"><h3>Menu</h3>{products.map(p=><div className="dash-row" key={p.id}><div><b>{p.name}</b><small>{money(p.price)} • {p.available?"Available":"Unavailable"}</small></div><div className="actions"><button className="mini" onClick={()=>toggle(p)}>{p.available?"Hide":"Show"}</button><button className="danger mini" onClick={()=>remove(p.id)}>Delete</button></div></div>)}</section></div>
 <section className="panel"><h3>Incoming orders</h3>{!orders.length&&<p className="muted">No orders.</p>}{orders.map(o=><div className="order-admin" key={o.id}><div><b>Order #{o.id}</b><small>{o.customer_name} • {o.address_text}</small><small>{o.items.map(i=>`${i.product_name} × ${i.quantity}`).join(", ")}</small></div><div className="actions"><span className="status">{o.status}</span>{o.status==="placed"&&<><button onClick={()=>updateStatus(o,"confirmed")}>Accept</button><button className="danger" onClick={()=>updateStatus(o,"rejected")}>Reject</button></>}{o.status==="confirmed"&&<button onClick={()=>updateStatus(o,"preparing")}>Start preparing</button>}{o.status==="preparing"&&<button onClick={()=>updateStatus(o,"ready")}>Ready for pickup</button>}</div></div>)}</section></>
}
function Stat({label,value}){return <div className="stat panel"><small>{label}</small><strong>{value}</strong></div>}

export function RiderDashboard(){
 const [orders,setOrders]=useState([]),[available,setAvailable]=useState([]),[error,setError]=useState("");
 const load=()=>{api.get("/rider/orders/").then(r=>setOrders(r.data)).catch(e=>setError(e.response?.data?.detail||"Rider access required"));api.post("/rider/available/").then(r=>setAvailable(r.data)).catch(()=>{})};
 useEffect(load,[]);
 const accept=async id=>{try{await api.post(`/rider/orders/${id}/accept/`);load()}catch(e){setError(e.response?.data?.detail||"Order unavailable")}};
 const next=async(o,status)=>{try{await api.post(`/rider/orders/${o.id}/status/`,{status});load()}catch(e){setError(e.response?.data?.detail||"Status update failed")}};
 if(error)return <div className="error">{error}</div>;
 return <><div className="dash-head"><div><div className="pill">Rider dashboard</div><h1>Deliveries</h1><p className="muted">Pick up ready orders and update their status.</p></div></div>
 <section className="panel"><h3>Available pickups</h3>{!available.length&&<p className="muted">No unassigned ready orders.</p>}{available.map(o=><div className="order-admin" key={o.id}><div><b>Order #{o.id} • {money(o.total)}</b><small>{o.restaurant_name} → {o.address_text}</small></div><button onClick={()=>accept(o.id)}>Accept delivery</button></div>)}</section>
 <section className="panel"><h3>My deliveries</h3>{!orders.length&&<p className="muted">No assigned deliveries.</p>}{orders.map(o=><div className="order-admin" key={o.id}><div><b>Order #{o.id}</b><small>{o.restaurant_name} → {o.address_text}</small></div><div className="actions"><span className="status">{o.status}</span>{o.status==="assigned"&&<button onClick={()=>next(o,"picked_up")}>Picked up</button>}{o.status==="picked_up"&&<button onClick={()=>next(o,"out")}>Out for delivery</button>}{o.status==="out"&&<button onClick={()=>next(o,"delivered")}>Delivered</button>}</div></div>)}</section></>
}

export function AdminDashboard(){
 const [stats,setStats]=useState(null),[restaurants,setRestaurants]=useState([]),[orders,setOrders]=useState([]),[riders,setRiders]=useState([]),[error,setError]=useState("");
 const load=()=>{api.get("/admin/dashboard/").then(r=>setStats(r.data)).catch(e=>setError(e.response?.data?.detail||"Admin access required"));api.get("/admin/restaurants/").then(r=>setRestaurants(r.data));api.get("/admin/orders/").then(r=>setOrders(r.data));api.get("/admin/riders/").then(r=>setRiders(r.data))};
 useEffect(load,[]);
 const approve=async(r,approved)=>{await api.post(`/admin/restaurants/${r.id}/approval/`,{approved});load()};
 const assign=async(o,rider_id)=>{await api.post(`/admin/orders/${o.id}/assign-rider/`,{rider_id});load()};
 if(error)return <div className="error">{error}</div>;
 return <><div className="dash-head"><div><div className="pill">Super admin</div><h1>Control center</h1><p className="muted">Manage restaurants, riders and orders.</p></div></div>
 {stats&&<div className="stats"><Stat label="Users" value={stats.users}/><Stat label="Restaurants" value={stats.restaurants}/><Stat label="Orders" value={stats.orders}/><Stat label="Delivered" value={stats.delivered_orders}/><Stat label="Revenue" value={money(stats.revenue)}/></div>}
 <section className="panel"><h3>Restaurants</h3>{restaurants.map(r=><div className="order-admin" key={r.id}><div><b>{r.name}</b><small>{r.owner||"No owner"} • {r.address}</small></div><div className="actions"><span className="status">{r.approved?"Approved":"Pending"}</span>{r.approved?<button className="danger" onClick={()=>approve(r,false)}>Disable</button>:<button onClick={()=>approve(r,true)}>Approve</button>}</div></div>)}</section>
 <section className="panel"><h3>Orders</h3>{orders.map(o=><div className="order-admin" key={o.id}><div><b>#{o.id} • {o.restaurant_name}</b><small>{o.customer_name} • {money(o.total)}</small></div><div className="actions"><span className="status">{o.status}</span><select value={o.rider||""} onChange={e=>e.target.value&&assign(o,e.target.value)}><option value="">Assign rider</option>{riders.map(r=><option key={r.id} value={r.id}>{r.username}</option>)}</select></div></div>)}</section>
 </>}
