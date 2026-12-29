import {useEffect, useState} from "react";
import {continueRender, delayRender, staticFile} from "remotion";
import {fitText, measureText} from "@remotion/layout-utils";
export const GRANDE = "Archivo Black Reel";
export const FORTE = "Poppins Reel";
export const useFontes = () => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all([
      new FontFace(GRANDE, `url(${staticFile("fontes/ArchivoBlack.woff2")})`).load(),
      new FontFace(FORTE, `url(${staticFile("fontes/Poppins600.woff2")})`, {weight: "600"}).load(),
      new FontFace(FORTE, `url(${staticFile("fontes/Poppins800.woff2")})`, {weight: "800"}).load(),
    ]).then((fs) => {
      fs.forEach((f) => (document.fonts as unknown as {add: (x: FontFace) => void}).add(f));
      setOk(true);
      continueRender(h);
    });
  }, [h]);
  return ok;
};
export const larg = (t: string, px: number) => measureText({text: t, fontFamily: GRANDE, fontSize: px, letterSpacing: "-0.015em"}).width;
export const cabe = (t: string, w: number) => fitText({text: t, fontFamily: GRANDE, withinWidth: w, letterSpacing: "-0.015em"}).fontSize;
