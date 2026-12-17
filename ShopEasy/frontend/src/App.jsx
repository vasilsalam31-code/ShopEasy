import { useEffect, useMemo, useState } from "react";
import { ArrowRight, Search, ShoppingBag, Heart, Truck, ShieldCheck, Headphones, Menu, X, Star, Plus, Minus, Sparkles, PackageCheck } from "lucide-react";

const fallbackProducts = [
  {id:1,name:"Studio Wireless Headphones",category:"Tech",price:3499,compare_at:4999,rating:4.8,description:"Immersive sound, all-day comfort and a beautifully minimal finish.",image_url:"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900"},
  {id:2,name:"Everyday Runner Sneakers",category:"Style",price:2899,compare_at:3999,rating:4.7,description:"A versatile everyday pair with a clean silhouette and cushioned feel.",image_url:"https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900"},
  {id:3,name:"Minimal Analog Watch",category:"Accessories",price:4299,compare_at:5999,rating:4.9,description:"A timeless design made for daily wear and special occasions.",image_url:"https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900"},
  {id:4,name:"Commuter Daypack",category:"Accessories",price:1999,compare_at:2799,rating:4.6,description:"Smart storage and a comfortable carry for wherever the day goes.",image_url:"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900"},
  {id:5,name:"Weekend Sunglasses",category:"Style",price:1499,compare_at:2199,rating:4.8,description:"An easy finishing touch with a modern frame and classic appeal.",image_url:"https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=900"},
  {id:6,name:"Creator Compact Camera",category:"Tech",price:18999,compare_at:22999,rating:4.9,description:"Capture everyday inspiration with crisp detail and intuitive controls.",image_url:"https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=900"}
];
const money = n => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:0}).format(n);

export default function App(){
  const [products,setProducts]=useState(fallbackProducts);
  const [query,setQuery]=useState("");
  const [category,setCategory]=useState("All");
  const [cart,setCart]=useState({});
  const [saved,setSaved]=useState([]);
  const [cartOpen,setCartOpen]=useState(false);
  const [menuOpen,setMenuOpen]=useState(false);
  const [apiStatus,setApiStatus]=useState("connecting");

  useEffect(()=>{
    fetch("/api/products").then(r=>{if(!r.ok) throw new Error("API unavailable"); return r.json();})
      .then(data=>{if(Array.isArray(data.products)&&data.products.length){setProducts(data.products);setApiStatus("connected");}else setApiStatus("demo");})
      .catch(()=>setApiStatus("demo"));
  },[]);
  const categories=["All",...new Set(products.map(p=>p.category))];
  const visible=useMemo(()=>products.filter(p=>(category==="All"||p.category===category)&&p.name.toLowerCase().includes(query.toLowerCase())),[products,category,query]);
  const cartItems=products.filter(p=>cart[p.id]).map(p=>({...p,qty:cart[p.id]}));
  const count=cartItems.reduce((s,p)=>s+p.qty,0);
  const total=cartItems.reduce((s,p)=>s+p.price*p.qty,0);
  const updateQty=(id,delta)=>setCart(old=>{const next={...old};next[id]=(next[id]||0)+delta;if(next[id]<=0)delete next[id];return next;});
  const toggleSaved=id=>setSaved(old=>old.includes(id)?old.filter(x=>x!==id):[...old,id]);

  return <div className="site">
    <div className="announcement"><Sparkles size={14}/> Thoughtful finds. Everyday favourites. Delivered to your door.</div>
    <header className="header">
      <a className="brand" href="#home">shop<span>easy</span><i>.</i></a>
      <nav className={menuOpen?"nav open":"nav"}><a href="#home" onClick={()=>setMenuOpen(false)}>Home</a><a href="#shop" onClick={()=>setMenuOpen(false)}>Shop</a><a href="#story" onClick={()=>setMenuOpen(false)}>Our story</a><a href="#benefits" onClick={()=>setMenuOpen(false)}>Why ShopEasy</a></nav>
      <div className="header-actions"><button className="icon-btn saved-btn" aria-label="Saved items" onClick={()=>document.getElementById("shop").scrollIntoView()}><Heart size={19}/><span>{saved.length}</span></button><button className="cart-trigger" onClick={()=>setCartOpen(true)}><ShoppingBag size={18}/> <span>Bag</span><b>{count}</b></button><button className="mobile-menu" aria-label="Toggle menu" onClick={()=>setMenuOpen(!menuOpen)}>{menuOpen?<X/>:<Menu/>}</button></div>
    </header>
    <main>
      <section className="hero" id="home"><div className="hero-copy"><div className="eyebrow"><span/> THE GOOD FINDS EDIT</div><h1>Good things.<br/><em>Great everyday.</em></h1><p>Meet the pieces that make your day a little better. Thoughtfully picked, easy to love, and always worth a closer look.</p><a className="button button-dark" href="#shop">Explore the collection <ArrowRight size={17}/></a><div className="hero-proof"><div className="avatars"><span>J</span><span>A</span><span>M</span><span>+</span></div><div><strong>Loved by curious shoppers</strong><small>Discover your next favourite</small></div></div></div><div className="hero-visual"><img src="https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=1400" alt="Bright contemporary shopping boutique"/><div className="image-note"><span>THE DAILY EDIT</span><strong>Find your<br/>kind of good.</strong><ArrowRight size={20}/></div><div className="round-stamp">CURATED<br/>WITH CARE</div></div></section>
      <section className="benefits" id="benefits"><div><Truck/><span><b>Delivery made easy</b><small>Free delivery over ₹999</small></span></div><div><ShieldCheck/><span><b>Shop with confidence</b><small>Secure checkout experience</small></span></div><div><Headphones/><span><b>Here when you need us</b><small>Friendly customer support</small></span></div><div><PackageCheck/><span><b>Picked with purpose</b><small>Quality-led collections</small></span></div></section>
      <section className="shop-section" id="shop"><div className="section-top"><div><div className="eyebrow">A LITTLE SOMETHING FOR YOU</div><h2>Find your next <em>favourite.</em></h2><p>Good design, useful details and pieces you'll reach for again.</p></div><div className="search"><Search size={18}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search the collection"/></div></div>
        <div className="filters">{categories.map(c=><button key={c} className={category===c?"selected":""} onClick={()=>setCategory(c)}>{c}</button>)}</div>
        <div className="product-grid">{visible.map((p,i)=><article className="product" key={p.id}><div className="product-photo"><img src={p.image_url} alt={p.name} loading="lazy"/><span className="product-tag">{i===0?"BESTSELLER":p.category.toUpperCase()}</span><button className={"heart "+(saved.includes(p.id)?"is-saved":"")} aria-label="Save product" onClick={()=>toggleSaved(p.id)}><Heart size={18} fill={saved.includes(p.id)?"currentColor":"none"}/></button><button className="quick-add" onClick={()=>updateQty(p.id,1)}><Plus size={17}/> Add to bag</button></div><div className="product-meta"><span>{p.category}</span><div className="rating"><Star size={13} fill="currentColor"/> {p.rating||"4.8"}</div></div><h3>{p.name}</h3><p className="description">{p.description}</p><div className="price"><strong>{money(p.price)}</strong>{p.compare_at>p.price&&<del>{money(p.compare_at)}</del>}</div></article>)}</div>
        {visible.length===0&&<div className="empty">No matching finds yet. Try another search.</div>}
        <div className="api-note"><span className={apiStatus==="connected"?"status-live":""}/>{apiStatus==="connected"?"Live catalogue connected to the ShopEasy API":"Showing curated preview products while the catalogue loads"}</div>
      </section>
      <section className="feature"><div className="feature-image"><img src="https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=1200" alt="Thoughtfully styled everyday essentials"/></div><div className="feature-copy"><div className="eyebrow">LESS SCROLL. MORE GOOD STUFF.</div><h2>A better kind of <em>browse.</em></h2><p>We believe the best shopping experience is simple: a considered collection, clear details and the freedom to find what feels right for you.</p><a href="#shop" className="text-link">Explore what's in store <ArrowRight size={17}/></a></div></section>
      <section className="story" id="story"><div className="eyebrow">THE SHOPEASY POINT OF VIEW</div><h2>Everyday essentials.<br/><em>Extraordinary little details.</em></h2><p>ShopEasy is your easy-going destination for useful, beautiful and thoughtful finds. Browse at your pace, discover something new and make room for the things you love.</p></section>
    </main>
    <footer><div className="footer-main"><div><a className="brand brand-light" href="#home">shop<span>easy</span><i>.</i></a><p>Good finds for the everyday.</p></div><div><b>Explore</b><a href="#shop">Shop all</a><a href="#benefits">Why ShopEasy</a><a href="#story">Our story</a></div><div><b>Need a hand?</b><a href="mailto:hello@shopeasy.example">Contact support</a><a href="#shop">Shopping help</a></div><div className="newsletter"><b>A little good in your inbox.</b><p>New finds and updates, occasionally.</p><form onSubmit={e=>{e.preventDefault();alert("Thanks for your interest! Newsletter signup will be connected to the backend.");}}><input type="email" required placeholder="Your email address"/><button aria-label="Subscribe"><ArrowRight/></button></form></div></div><div className="footer-bottom"><span>© 2026 ShopEasy. All rights reserved.</span><span>Made for the everyday.</span></div></footer>
    {cartOpen&&<div className="overlay" onClick={()=>setCartOpen(false)}><aside className="cart-panel" onClick={e=>e.stopPropagation()}><div className="cart-head"><div><span className="eyebrow">YOUR PICKS</span><h2>Your bag ({count})</h2></div><button className="icon-btn" onClick={()=>setCartOpen(false)} aria-label="Close bag"><X/></button></div>{cartItems.length? <><div className="cart-list">{cartItems.map(p=><div className="cart-line" key={p.id}><img src={p.image_url} alt=""/><div className="cart-line-info"><b>{p.name}</b><span>{money(p.price)}</span><div className="qty"><button onClick={()=>updateQty(p.id,-1)}><Minus size={13}/></button>{p.qty}<button onClick={()=>updateQty(p.id,1)}><Plus size={13}/></button></div></div></div>)}</div><div className="cart-total"><span>Subtotal</span><strong>{money(total)}</strong></div><p className="checkout-hint">Checkout and payment will be enabled when an order/payment provider is configured.</p><button className="button button-dark checkout" onClick={()=>alert("Checkout is a demo placeholder. Connect a payment provider before accepting orders.")}>Continue to checkout <ArrowRight size={17}/></button></>:<div className="empty-cart"><ShoppingBag size={35}/><h3>Your bag is waiting</h3><p>Add something lovely from the collection.</p><button className="button button-dark" onClick={()=>{setCartOpen(false);document.getElementById("shop").scrollIntoView();}}>Explore products</button></div>}</aside></div>}
  </div>;
}
