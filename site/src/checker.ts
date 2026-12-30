/** Starts the worker with the Python checker and gives it files. */

import type { SourceFile } from "./files.ts";
import { type Problem, parseReview, type Review } from "./review.ts";
import type { CheckAnswer, CheckRequest } from "./worker-messages.ts";

export class Checker {
  /** Fulfilled when Python and the checker are loaded. */
  readonly ready: Promise<void>;
  readonly #worker: Worker;

  constructor() {
    this.#worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
    this.ready = new Promise((resolve, reject) => {
      this.#worker.addEventListener("message", (event: MessageEvent<string>) => {
        if (event.data === "ready") resolve();
        else reject(new Error(event.data));
      });
      this.#worker.addEventListener("error", (event) => reject(new Error(event.message)));
    });
  }

  /** The files can be sent before the checker is ready; they wait in the worker. */
  async check(files: readonly SourceFile[]): Promise<Review | Problem> {
    const { port1, port2 } = new MessageChannel();
    const answer = new Promise<CheckAnswer>((resolve) => {
      port1.onmessage = (event: MessageEvent<CheckAnswer>) => resolve(event.data);
    });
    const request: CheckRequest = { files };
    this.#worker.postMessage(request, [port2]);
    const result = await answer;
    port1.close();
    if ("failure" in result) throw new Error(result.failure);
    return parseReview(result.review);
  }
}
