"""Look and feel: styles, mascot and header."""
import base64

FACE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">
<style>.e{animation:b 4s infinite;transform-origin:60px 62px}
@keyframes b{0%,92%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}</style>
<rect x="14" y="30" width="92" height="76" rx="34" fill="#FFB340"/>
<path d="M60 6 106 24 60 42 14 24Z" fill="#F4F6FF"/>
<path d="M96 28v22" stroke="#F4F6FF" stroke-width="4"/>
<rect x="28" y="48" width="64" height="34" rx="17" fill="#17193B"/>
<g class="e" fill="#8EF0D0"><circle cx="46" cy="64" r="6"/>
<circle cx="74" cy="64" r="6"/></g>
<path d="M48 90q12 9 24 0" stroke="#17193B" stroke-width="5" fill="none"
 stroke-linecap="round"/></svg>"""
FACE_URI = "data:image/svg+xml;base64," + base64.b64encode(FACE.encode()).decode()

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=DM+Sans:wght@400;500;700&display=swap');
html, body, p, button, textarea {font-family:'DM Sans',sans-serif;}
.stApp {background:radial-gradient(900px 420px at 50% -10%,#30358066,transparent),#121330;overflow-x:hidden;}
#MainMenu, footer, .stAppDeployButton {display:none;}
.hero {display:flex;gap:18px;align-items:center;margin-bottom:18px;}
.hero img {width:88px;flex-shrink:0;animation:float 5s ease-in-out infinite;}
.hero h1 {font-family:'Bricolage Grotesque',sans-serif;font-size:2.6rem;padding:0;margin:0;}
.hero p {margin:4px 0 0;color:#B9BCE4;}
.stButton button {min-height:60px;width:100%;border-radius:14px;
  border:1px solid #3B3F7A;background:#1C1E47;text-align:left;}
.stButton button:hover {border-color:#FFB340;color:#FFB340;}
[data-testid="stChatMessage"] {border-radius:18px;padding:16px;background:#1C1E47;}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"])
  {flex-direction:row-reverse;margin-left:20%;width:80%;box-sizing:border-box;background:#3D47A8;}
.dots span {display:inline-block;width:8px;height:8px;margin:3px;border-radius:50%;
  background:#FFB340;animation:float 1s infinite;}
.dots span:nth-child(2){animation-delay:.15s} .dots span:nth-child(3){animation-delay:.3s}
@keyframes float {50%{transform:translateY(-7px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""

HERO = f"""<div class="hero"><img src="{FACE_URI}" alt="Ace mascot">
<div><h1>Ace</h1><p>Your student support companion for exams,
attendance and campus rules.</p></div></div>"""
DOTS = '<div class="dots"><span></span><span></span><span></span></div>'