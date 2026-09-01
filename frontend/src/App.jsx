import React, {useEffect, useState} from "react";
import {Routes, Route, Link, useNavigate, useParams} from "react-router-dom";
import api from "./api";
import {RestaurantDashboard, RiderDashboard, AdminDashboard} from "./AppDashboard.jsx";

const money = (n) => `₹${Number(n || 0).toFixed(2)}`;

export default function App(){
  const [cart,setCart] = useState(() => JSON.parse(localStorage.getItem("cart") || "[]"));
  const [user,setUser] = useState(null);

  useEffect(() => localStorage.setItem("cart",JSON.stringify(cart)),[cart]);
  useEffect(() => {
    api.get("/auth/me/").then(r => setUser(r.data)).catch(() => setUser(null));
  },[]);

  return <Layout cart={cart} setCart={setCart} user={user} setUser={setUser}/>;
}

function Layout({cart,setCart,user,setUser}){
  const nav = useNavigate();
  const logout = () => {
    localStorage.removeItem("access");
    setUser(null);
    nav("/");
  };
  const role = user?.role;

  return <div className="app">
    <header>
      <Link className="brand" to="/">🍴 FreeDelivery</Link>
      <nav>
        <Link to="/">Home</Link>
        <Link to="/orders">Orders</Link>
        <Link to="/addresses">Addresses</Link>
        <Link to="/cart">Cart ({cart.reduce((s,x)=>s+x.quantity,0)})</Link>
        {role === "restaurant" && <Link to="/restaurant">Restaurant</Link>}
        {role === "rider" && <Link to="/rider">Rider</Link>}
        {role === "admin" && <Link to="/admin-dashboard">Admin</Link>}
        {user
          ? <><span className="welcome">Hi, {user.first_name || user.username}</span><button className="ghost" onClick={logout}>Logout</button></>
          : <Link to="/login">Login</Link>}
      </nav>
    </header>

    <main>
      <Routes>
        <Route path="/" element={<Home cart={cart} setCart={setCart}/>}/>
        <Route path="/restaurant/:id" element={<Restaurant cart={cart} setCart={setCart}/>}/>
        <Route path="/login" element={<Login setUser={setUser}/>}/>
        <Route path="/register" element={<Register setUser={setUser}/>}/>
        <Route path="/cart" element={<Cart cart={cart} setCart={setCart} user={user}/>}/>
        <Route path="/addresses" element={<Addresses user={user}/>}/>
        <Route path="/orders" element={<Orders user={user}/>}/>
        <Route path="/orders/:id" element={<Order/>}/>
        <Route path="/restaurant" element={<RestaurantDashboard/>}/>
        <Route path="/rider" element={<RiderDashboard/>}/>
        <Route path="/admin-dashboard" element={<AdminDashboard/>}/>
      </Routes>
    </main>

    <footer>FreeDelivery • COD • No paid APIs</footer>
  </div>;
}

function Home({cart,setCart}){
  const [restaurants,setRestaurants]=useState([]);
  const [products,setProducts]=useState([]);
  const [q,setQ]=useState("");

  useEffect(()=>{
    api.get("/restaurants/?open=1").then(r=>setRestaurants(r.data));
    api.get("/search/").then(r=>setProducts(r.data));
  },[]);

  const search = async (e) => {
    e.preventDefault();
    setProducts((await api.get(`/search/?q=${encodeURIComponent(q)}`)).data);
  };

  return <>
    <section className="hero">
      <div>
        <div className="pill">100% free stack</div>
        <h1>Good food.<br/><span>Simple delivery.</span></h1>
        <p>Order from local restaurants with Cash on Delivery.</p>
        <form onSubmit={search}>
          <input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search biryani, pizza, burgers..."/>
          <button>Search</button>
        </form>
      </div>
      <div className="hero-art">🥘</div>
    </section>

    <h2>Restaurants</h2>
    <div className="grid">
      {restaurants.map(r=><Link className="card" to={`/restaurant/${r.id}`} key={r.id}>
        <div className="photo">🍽️</div>
        <h3>{r.name}</h3>
        <p>{r.description}</p>
        <small>{r.address}</small>
      </Link>)}
    </div>

    <h2>Popular food</h2>
    <div className="grid">
      {products.map(p=><ProductCard p={p} cart={cart} setCart={setCart} key={p.id}/>)}
    </div>
  </>;
}

function ProductCard({p,cart,setCart}){
  const add = () => {
    const old = cart.find(x=>x.product_id===p.id);
    if(old) setCart(cart.map(x=>x.product_id===p.id ? {...x,quantity:x.quantity+1}:x));
    else setCart([...cart,{
      product_id:p.id,name:p.name,price:Number(p.price),quantity:1,
      restaurant:p.restaurant,restaurant_name:p.restaurant_name
    }]);
  };
  return <div className="card product">
    <div className="photo">{p.category_name==="Pizza"?"🍕":p.category_name==="Burgers"?"🍔":"🥘"}</div>
    <div className="product-row">
      <div><h3>{p.name}</h3><p>{p.description}</p></div>
      <b>{money(p.price)}</b>
    </div>
    <button onClick={add}>Add to cart</button>
  </div>;
}

function Restaurant({cart,setCart}){
  const {id}=useParams();
  const [items,setItems]=useState([]);
  const [name,setName]=useState("Menu");

  useEffect(()=>{
    api.get(`/restaurants/${id}/products/`).then(r=>{
      setItems(r.data);
      if(r.data[0]) setName(r.data[0].restaurant_name);
    });
  },[id]);

  return <>
    <Link className="back" to="/">← Back</Link>
    <h1>{name}</h1>
    <div className="grid">{items.map(p=><ProductCard p={p} cart={cart} setCart={setCart} key={p.id}/>)}</div>
  </>;
}

function Auth({title,submit,form,setForm,error,linkText,linkTo}){
  return <div className="auth"><div className="auth-box">
    <div className="pill">FreeDelivery</div>
    <h1>{title}</h1>
    {error && <div className="error">{error}</div>}
    <form onSubmit={submit}>
      <input required placeholder="Username" value={form.username||""} onChange={e=>setForm({...form,username:e.target.value})}/>
      {title==="Register" && <>
        <input placeholder="First name" value={form.first_name||""} onChange={e=>setForm({...form,first_name:e.target.value})}/>
        <input type="email" placeholder="Email (optional)" value={form.email||""} onChange={e=>setForm({...form,email:e.target.value})}/>
      </>}
      <input required minLength="6" type="password" placeholder="Password (6+ characters)" value={form.password||""} onChange={e=>setForm({...form,password:e.target.value})}/>
      <button>{title}</button>
    </form>
    <p className="center"><Link to={linkTo}>{linkText}</Link></p>
  </div></div>;
}

function Login({setUser}){
  const nav=useNavigate();
  const [form,setForm]=useState({username:"",password:""});
  const [error,setError]=useState("");
  const submit=async e=>{
    e.preventDefault(); setError("");
    try{
      const r=await api.post("/auth/login/",form);
      localStorage.setItem("access",r.data.access);
      setUser(r.data.user);
      nav("/");
    }catch(x){setError(x.response?.data?.detail || "Login failed");}
  };
  return <Auth title="Login" submit={submit} form={form} setForm={setForm} error={error} linkText="Create an account" linkTo="/register"/>;
}

function Register({setUser}){
  const nav=useNavigate();
  const [form,setForm]=useState({username:"",password:"",first_name:"",email:""});
  const [error,setError]=useState("");
  const submit=async e=>{
    e.preventDefault(); setError("");
    try{
      const r=await api.post("/auth/register/",form);
      localStorage.setItem("access",r.data.access);
      setUser(r.data.user);
      nav("/");
    }catch(x){
      const d=x.response?.data;
      setError(d?.username?.[0] || d?.detail || "Registration failed");
    }
  };
  return <Auth title="Register" submit={submit} form={form} setForm={setForm} error={error} linkText="Already have an account? Login" linkTo="/login"/>;
}

function Cart({cart,setCart,user}){
  const nav=useNavigate();
  const [addresses,setAddresses]=useState([]);
  const [addressId,setAddressId]=useState("");
  const [message,setMessage]=useState("");
  const [busy,setBusy]=useState(false);

  useEffect(()=>{
    if(user) api.get("/addresses/").then(r=>{
      setAddresses(r.data);
      if(r.data[0]) setAddressId(r.data[0].id);
    });
  },[user]);

  const subtotal=cart.reduce((s,x)=>s+x.price*x.quantity,0);
  const fee=subtotal>0&&subtotal<300?40:0;
  const total=subtotal+fee;

  const change=(id,d)=>setCart(cart.map(x=>x.product_id===id?{...x,quantity:Math.max(0,x.quantity+d)}:x).filter(x=>x.quantity));
  const place=async()=>{
    if(!user)return nav("/login");
    if(!addressId)return setMessage("Add a delivery address first.");
    setBusy(true);
    try{
      const r=await api.post("/orders/place/",{
        items:cart.map(x=>({product_id:x.product_id,quantity:x.quantity})),
        address_id:addressId
      });
      setCart([]);
      nav(`/orders/${r.data.id}`);
    }catch(x){setMessage(x.response?.data?.detail||"Could not place order.");}
    finally{setBusy(false);}
  };

  return <>
    <h1>Your cart</h1>
    {message&&<div className="error">{message}</div>}
    {!cart.length ? <div className="empty">Your cart is empty.<Link to="/">Browse food</Link></div> :
      <div className="cart-layout">
        <section className="panel">{cart.map(x=><div className="cart-item" key={x.product_id}>
          <div><b>{x.name}</b><small>{money(x.price)} each</small></div>
          <div><button className="mini" onClick={()=>change(x.product_id,-1)}>−</button> <span>{x.quantity}</span> <button className="mini" onClick={()=>change(x.product_id,1)}>+</button></div>
        </div>)}</section>
        <aside className="panel summary">
          <h3>Summary</h3><div>Subtotal <b>{money(subtotal)}</b></div><div>Delivery <b>{money(fee)}</b></div><hr/><div className="total">Total <b>{money(total)}</b></div>
          <h4>Delivery address</h4>
          {user ? addresses.length ?
            <select value={addressId} onChange={e=>setAddressId(e.target.value)}>{addresses.map(a=><option key={a.id} value={a.id}>{a.label}: {a.full_address}</option>)}</select>
            : <p><Link to="/addresses">Add an address</Link></p>
            : <p>Login to checkout.</p>}
          <div className="cod">💵 Cash on Delivery</div>
          <button disabled={busy} onClick={place}>{busy?"Placing...":"Place order"}</button>
        </aside>
      </div>}
  </>;
}

function Addresses({user}){
  const [items,setItems]=useState([]);
  const [form,setForm]=useState({label:"Home",full_address:"",is_default:false});

  useEffect(()=>{if(user)api.get("/addresses/").then(r=>setItems(r.data))},[user]);
  if(!user)return <div className="empty">Please <Link to="/login">login</Link>.</div>;

  const add=async e=>{
    e.preventDefault();
    const r=await api.post("/addresses/",form);
    setItems([...items,r.data]);
    setForm({label:"Home",full_address:"",is_default:false});
  };
  const remove=async id=>{await api.delete(`/addresses/${id}/`);setItems(items.filter(x=>x.id!==id));};

  return <>
    <h1>Your addresses</h1>
    <div className="two-col">
      <form className="panel" onSubmit={add}>
        <h3>Add address</h3><input value={form.label} onChange={e=>setForm({...form,label:e.target.value})} placeholder="Home / Work"/>
        <textarea required rows="5" value={form.full_address} onChange={e=>setForm({...form,full_address:e.target.value})} placeholder="Full address"/>
        <label className="check"><input type="checkbox" checked={form.is_default} onChange={e=>setForm({...form,is_default:e.target.checked})}/> Default address</label>
        <button>Save</button>
      </form>
      <section className="panel"><h3>Saved</h3>{items.map(a=><div className="saved" key={a.id}><b>{a.label}{a.is_default?" • Default":""}</b><p>{a.full_address}</p><button className="danger" onClick={()=>remove(a.id)}>Delete</button></div>)}</section>
    </div>
  </>;
}

function Orders({user}){
  const [items,setItems]=useState([]);
  useEffect(()=>{if(user)api.get("/orders/").then(r=>setItems(r.data))},[user]);
  if(!user)return <div className="empty">Please <Link to="/login">login</Link>.</div>;
  return <>
    <h1>Your orders</h1>
    {!items.length?<div className="empty">No orders yet.</div>:
      <div className="order-list">{items.map(o=><Link className="panel order-row" to={`/orders/${o.id}`} key={o.id}>
        <div><b>Order #{o.id}</b><small>{o.restaurant_name}</small></div>
        <div><span className="status">{o.status.replaceAll("_"," ")}</span><b>{money(o.total)}</b></div>
      </Link>)}</div>}
  </>;
}

function Order(){
  const {id}=useParams();
  const [o,setO]=useState(null);
  useEffect(()=>{api.get(`/orders/${id}/`).then(r=>setO(r.data))},[id]);
  if(!o)return <p>Loading...</p>;
  const steps=["placed","confirmed","preparing","ready","assigned","picked_up","out","delivered"];
  const idx=steps.indexOf(o.status);

  return <>
    <Link className="back" to="/orders">← Orders</Link>
    <div className="order-header"><div><p className="muted">Order #{o.id}</p><h1>{o.status.replaceAll("_"," ")}</h1></div><b className="big-price">{money(o.total)}</b></div>
    <div className="timeline">{steps.map((s,i)=><div className={(idx>=i?"done ":"")+"step"} key={s}><div className="dot">{idx>=i?"✓":i+1}</div><span>{s.replaceAll("_"," ")}</span></div>)}</div>
    <div className="two-col">
      <section className="panel"><h3>Items</h3>{o.items.map(x=><div className="cart-item" key={x.id}><span>{x.product_name} × {x.quantity}</span><b>{money(x.line_total)}</b></div>)}</section>
      <aside className="panel"><h3>Delivery</h3><p>{o.address_text}</p><div className="cod">💵 Cash on Delivery</div></aside>
    </div>
  </>;
}
