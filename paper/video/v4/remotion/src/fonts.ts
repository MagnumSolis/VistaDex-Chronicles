import "@fontsource/fraunces/400.css";
import "@fontsource/fraunces/600.css";
import "@fontsource/instrument-sans/400.css";
import "@fontsource/instrument-sans/500.css";
import "@fontsource/instrument-sans/600.css";
import "@fontsource/jetbrains-mono/400.css";
import "@fontsource/jetbrains-mono/500.css";
import { continueRender, delayRender } from "remotion";
const h = delayRender("fonts", { timeoutInMilliseconds: 60000 });
let done = false; const finish = () => { if (!done) { done = true; continueRender(h); } };
setTimeout(finish, 8000);
Promise.all([
  "400 40px Fraunces", "600 40px Fraunces", "400 30px 'Instrument Sans'", "500 30px 'Instrument Sans'", "600 30px 'Instrument Sans'",
  "400 20px 'JetBrains Mono'", "500 20px 'JetBrains Mono'",
].map(f => document.fonts.load(f))).then(finish).catch(finish);
