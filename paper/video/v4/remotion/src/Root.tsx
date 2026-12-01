import React from "react";
import { Composition, staticFile } from "remotion";
import { Demo, Timeline } from "./Video";

const calc = async ({ props }: { props: { file: string; tl?: Timeline } }) => {
  const tl: Timeline = await fetch(staticFile(props.file)).then(r => r.json());
  return { durationInFrames: Math.ceil(tl.duration * tl.fps), fps: tl.fps, props: { ...props, tl } };
};
const Comp: React.FC<{ file: string; tl?: Timeline }> = ({ tl }) => (tl ? <Demo tl={tl} /> : null);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Demo" component={Comp} width={1920} height={1080} fps={30} durationInFrames={300}
      defaultProps={{ file: "timeline-demo.json" }} calculateMetadata={calc} />
    <Composition id="Teaser" component={Comp} width={1920} height={1080} fps={30} durationInFrames={300}
      defaultProps={{ file: "timeline-teaser.json" }} calculateMetadata={calc} />
  </>
);
