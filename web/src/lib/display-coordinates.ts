/** Display-only immutable clock values; never skip native clock validation or evaluation. */
export class DisplayCoordinates {
  private values?: number[];

  read(source: Float64Array): number[] {
    const previous = this.values;
    if (
      previous &&
      previous.length === source.length &&
      source.every((value, index) => Object.is(value, previous[index]))
    )
      return previous;
    this.values = Array.from(source);
    return this.values;
  }
}
