import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it } from "vitest";
import { VoiceAuditions } from "../src/components/VoiceAuditions";
import type { CreationHistoryItem } from "../src/api";
afterEach(cleanup);
it("同一音色切换参数样例时播放对应文件", () => {
  const items = ["default", "stability_low"].map((profile, index) => ({ id: profile, mode: "audio", state: "completed", prompt: "统一原文", voice_name: "Roger", voice_gender: "male", voice_id: "roger", sample_profile: profile, sample_label: index ? "低稳定性" : "默认参数", created_at: 1, artifacts: [{kind: "audio", name: `${profile}.mp3`, submit_id: profile}] })) as CreationHistoryItem[];
  const view = render(<VoiceAuditions items={items} />);
  expect(view.container.querySelector("audio")?.src).toContain("default.mp3");
  fireEvent.change(screen.getByRole("combobox", {name: "参数样例"}), {target: {value: "stability_low"}});
  expect(view.container.querySelectorAll("audio")).toHaveLength(1);
  expect(view.container.querySelector("audio")?.src).toContain("stability_low.mp3");
});
it("男女分栏，隐藏重复原文，分类下拉不丢失未分类音色", () => {
  const items = ["male", "female", "unknown"].map((gender, index) => ({ id: String(index), mode: "audio", state: "completed", prompt: "不应显示的统一原文", voice_name: `音色${index}`, voice_gender: gender, voice_id: String(index), created_at: 1, artifacts: [{kind: "audio", name: "voice.mp3", submit_id: String(index)}] })) as CreationHistoryItem[];
  render(<VoiceAuditions items={items} />);
  expect(within(screen.getByRole("region", {name: "男声"})).getByText("音色0")).toBeInTheDocument();
  expect(within(screen.getByRole("region", {name: "女声"})).getByText("音色1")).toBeInTheDocument();
  expect(screen.queryByText("不应显示的统一原文")).not.toBeInTheDocument();
  fireEvent.change(screen.getByRole("combobox", {name: "音色分类"}), {target: {value: "unknown"}});
  expect(screen.getByText("音色2")).toBeInTheDocument();
  expect(screen.queryByText("音色0")).not.toBeInTheDocument();
});
