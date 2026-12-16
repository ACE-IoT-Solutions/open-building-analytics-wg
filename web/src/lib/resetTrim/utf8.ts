/** Owned encoding storage only; native admission and results are never retained here. */
export class Utf8InputBuffer {
  private encoder = new TextEncoder();
  private bytes?: Uint8Array<ArrayBuffer>;

  encode(text: string): Uint8Array<ArrayBuffer> {
    try {
      // A UTF-16 code unit needs at most three UTF-8 bytes, including lone surrogates.
      const capacity = 3 * text.length;
      if (!this.bytes || this.bytes.length < capacity) {
        this.clear();
        this.bytes = new Uint8Array(capacity);
      }
      const { read, written } = this.encoder.encodeInto(text, this.bytes);
      if (read !== text.length)
        throw new Error("Incomplete UTF-8 input encoding");
      return this.bytes.subarray(0, written);
    } catch (error) {
      this.clear();
      throw error;
    }
  }

  clear() {
    this.bytes?.fill(0);
    this.bytes = undefined;
  }
}
