import React from "react";
import { Composition } from "remotion";
import { TikTokVideoComposition } from "./components/VideoComposition";
import activeProjectData from "./generated/active-project.json";
import { VideoProjectSchema, type VideoProject } from "./schema/videoSchema";

const project: VideoProject = VideoProjectSchema.parse(activeProjectData);

const totalFrames = project.scenes.reduce((acc, scene) => {
  const durMs = scene.durationMs ?? 3500;
  return acc + Math.max(15, Math.round((durMs / 1000) * project.fps));
}, 0);

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="TikTokTutorial"
      component={TikTokVideoComposition}
      durationInFrames={Math.max(30, totalFrames)}
      fps={project.fps}
      width={project.width}
      height={project.height}
      defaultProps={{ project }}
    />
  );
};
