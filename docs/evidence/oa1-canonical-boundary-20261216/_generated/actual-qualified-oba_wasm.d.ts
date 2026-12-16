/* tslint:disable */
/* eslint-disable */

/**
 * Immutable native input snapshot; each run still evaluates current parameters and binding.
 */
export class AparBatch {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Decode typed columns once after checking the selected native rule's availability.
     */
    constructor(id: string, timestamps: Float64Array, columns: object, equipment_ids: any);
    /**
     * Evaluate the snapshot with fresh parameters and explicit qualified context.
     */
    run(id: string, params: any, apar_binding: any): any;
}

/**
 * Owned JSON history transport; no admission, parameters, state or result is cached.
 */
export class EconomizerBatch {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Decode an immutable source request once, after ordinary native availability.
     */
    constructor(id: string, request: any);
    /**
     * Replace parameters from fresh lexical JSON and perform the full native batch.
     * Original history, binding and weather remain private and caller-independent.
     */
    run(id: string, params: any): string;
}

/**
 * Explicit owned RESET/TRIM input handle; every decision and output is freshly evaluated.
 */
export class ResetTrimBatch {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Evaluate every row before validating the initial window, preserving text kinds.
     */
    evaluate_view(id: string, request: any, index: any): string;
    /**
     * Copy the complete UTF-8 input and freshly evaluate every row before viewing it.
     */
    evaluate_view_utf8(id: string, request: any, index: any): string;
    /**
     * Serialize the complete unchanged current result on demand.
     */
    export_json(): string;
    /**
     * Drop only the current result, preserving the unadmitted input transport.
     */
    invalidate_result(): void;
    /**
     * Check ordinary catalog availability before creating an empty history transport.
     */
    constructor(id: string);
    /**
     * Evaluate the full current JSON; only an identical last history token can reuse parsing.
     */
    run(id: string, request: any): string;
    /**
     * Evaluate explicit owned UTF-8 transport with the same fresh native evaluator.
     * Availability precedes kind and UTF-8 decoding; caller byte storage is never retained.
     */
    run_utf8(id: string, request: any): string;
    /**
     * Serialize original rows only; caller retains the original JS start metadata.
     */
    window_json(section: any, start: any, count: any): string;
}

/**
 * Complete immutable native result; views borrow it and full export remains lazy.
 */
export class UnitaryFcuResult {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Serialize the complete native response on explicit export.
     */
    export_json(): string;
    /**
     * Borrow the initial bounded presentation view.
     */
    snapshot_json(): string;
    /**
     * Validate uncoerced JavaScript arguments and borrow a bounded page.
     */
    window_json(section: any, start: any): string;
}

/**
 * Complete immutable native result; views borrow it and full export remains lazy.
 */
export class UnitarySzvavResult {
    private constructor();
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Serialize the complete native response on explicit export.
     */
    export_json(): string;
    /**
     * Borrow the initial bounded presentation view.
     */
    snapshot_json(): string;
    /**
     * Validate uncoerced JavaScript arguments and borrow a bounded page.
     */
    window_json(section: any, start: any): string;
}

/**
 * Owned lexical JSON syntax only. No admission, clock, configuration or result is retained.
 */
export class VpaccBatch {
    free(): void;
    [Symbol.dispose](): void;
    /**
     * Perform the full native batch using the original request parameters.
     */
    evaluate(id: string): string;
    /**
     * Decode an immutable source request after the ordinary availability preflight.
     */
    constructor(id: string, request: any);
    /**
     * Decode fresh parameter syntax and repeat every admission phase and every original row.
     */
    run(id: string, params: any): string;
}

/**
 * Project a complete ordered UTC-text APAR clock without manufacturing cadence.
 */
export function apar_utc_seconds(values: any): Float64Array;

/**
 * Read one compiled rule card.
 */
export function describe(id: string): any;

/**
 * Check native availability before decoding browser request fields.
 */
export function ensure_native(id: string): void;

/**
 * Availability-first additive API; failures throw the unchanged native JSON envelope.
 */
export function evaluate_unitary_fcu_owned(id: string, request_json: any): UnitaryFcuResult;

/**
 * Availability-first additive API; failures throw the unchanged native JSON envelope.
 */
export function evaluate_unitary_szvav_owned(id: string, request_json: any): UnitarySzvavResult;

/**
 * List compiled rule-card metadata.
 */
export function list_rules(): any;

/**
 * Check C6 native availability before examining a request or its original clock strings.
 */
export function preflight_aircx(condition_id: string): void;

/**
 * Validate raw binding and parameter JSON before CSV decoding or clock selection.
 * Availability is checked even when the configuration is not a string.
 */
export function preflight_aircx_configuration(condition_id: string, configuration_json: any): string;

/**
 * Validate actual params/binding/weather presence before parsing caller history CSV.
 */
export function preflight_economizer(id: string, request: any): string;

/**
 * Check native capability and fixed source binding without reading caller payload.
 */
export function preflight_schedule_runtime(id: string): string;

/**
 * Validate actual current screen configuration before local CSV mapping/clock conversion.
 */
export function preflight_screening(id: string, params: any, screening_binding: any): void;

/**
 * Refuse unavailable or inconsistent cards without reading a browser payload.
 */
export function preflight_unitary_fcu(id: string): string;

/**
 * Refuse unavailable or inconsistent cards without reading a browser payload.
 */
export function preflight_unitary_szvav(id: string): string;

/**
 * Run one rule with SI typed-array columns. NaN inputs represent missing observations.
 * Outputs use Int8Array codes -1 unknown, 0 false, 1 true and a JSON-compatible summary.
 */
export function run(id: string, timestamps: Float64Array, columns: object, params: any): any;

/**
 * Evaluate an explicit JSON-string request and return the exact ten-field JSON or error envelope.
 * No serde-wasm conversion of arbitrary-precision JSON numbers, clock rounding or JS math occurs.
 */
export function run_aircx(condition_id: string, request_json: any): string;

/**
 * Run a native APAR batch with SI numeric columns and qualified context binding.
 * Reserved equipment labels travel as an exact separate string array.
 */
export function run_apar(id: string, timestamps: Float64Array, columns: object, params: any, apar_binding: any, equipment_ids: any): any;

/**
 * Exact retrospective economizer batch. Availability precedes even JsValue string decoding.
 */
export function run_economizer(id: string, request: any): string;

/**
 * Run a complete exact RESET/TRIM batch as raw JSON text.
 * Catalog availability precedes decoding the caller's JavaScript value.
 */
export function run_reset_trim(id: string, request: any): string;

/**
 * Evaluate original JSON text through the actual native batch core.
 */
export function run_schedule_runtime(id: string, request_json: any): string;

/**
 * Explicit-binding six-screen entry point. Availability and native configuration come first.
 */
export function run_screening(id: string, timestamps: Float64Array, columns: object, params: any, screening_binding: any, equipment_ids: any, timestamps_utc: any, foreign_apar_binding: any): any;

/**
 * Source-only typed-array batch transport retaining optional equipment labels as strings.
 * Native Source shape/identity guards run before any predicate; canonical ABI is unchanged.
 */
export function run_source(id: string, timestamps: Float64Array, columns: object, params: any, equipment_ids: any): any;

/**
 * Preserve original JSON text and numeric lexemes until the native strict parser.
 */
export function run_unitary_fcu(id: string, request_json: any): string;

/**
 * Preserve original JSON text and numeric lexemes until the native strict parser.
 */
export function run_unitary_szvav(id: string, request_json: any): string;

/**
 * Evaluate an original JSON request and return the complete rich JSON envelope.
 * Availability precedes any JsValue access; lexical clocks and numbers stay native.
 */
export function run_vpacc(id: string, request_json: any): string;

/**
 * Strict UTC text to correctly rounded unique f64 clock coordinates, before any JS date parsing.
 */
export function source_utc_seconds(values: any): Float64Array;

export type InitInput = RequestInfo | URL | Response | BufferSource | WebAssembly.Module;

export interface InitOutput {
    readonly memory: WebAssembly.Memory;
    readonly __wbg_aparbatch_free: (a: number, b: number) => void;
    readonly __wbg_economizerbatch_free: (a: number, b: number) => void;
    readonly __wbg_resettrimbatch_free: (a: number, b: number) => void;
    readonly __wbg_unitaryfcuresult_free: (a: number, b: number) => void;
    readonly __wbg_unitaryszvavresult_free: (a: number, b: number) => void;
    readonly __wbg_vpaccbatch_free: (a: number, b: number) => void;
    readonly apar_utc_seconds: (a: any) => [number, number, number];
    readonly aparbatch_new: (a: number, b: number, c: any, d: any, e: any) => [number, number, number];
    readonly aparbatch_run: (a: number, b: number, c: number, d: any, e: any) => [number, number, number];
    readonly describe: (a: number, b: number) => [number, number, number];
    readonly economizerbatch_new: (a: number, b: number, c: any) => [number, number, number];
    readonly economizerbatch_run: (a: number, b: number, c: number, d: any) => [number, number, number, number];
    readonly ensure_native: (a: number, b: number) => [number, number];
    readonly evaluate_unitary_fcu_owned: (a: number, b: number, c: any) => [number, number, number];
    readonly evaluate_unitary_szvav_owned: (a: number, b: number, c: any) => [number, number, number];
    readonly list_rules: () => [number, number, number];
    readonly preflight_aircx: (a: number, b: number) => [number, number];
    readonly preflight_aircx_configuration: (a: number, b: number, c: any) => [number, number];
    readonly preflight_economizer: (a: number, b: number, c: any) => [number, number, number, number];
    readonly preflight_schedule_runtime: (a: number, b: number) => [number, number];
    readonly preflight_screening: (a: number, b: number, c: any, d: any) => [number, number];
    readonly preflight_unitary_fcu: (a: number, b: number) => [number, number];
    readonly preflight_unitary_szvav: (a: number, b: number) => [number, number];
    readonly resettrimbatch_evaluate_view: (a: number, b: number, c: number, d: any, e: any) => [number, number, number, number];
    readonly resettrimbatch_evaluate_view_utf8: (a: number, b: number, c: number, d: any, e: any) => [number, number, number, number];
    readonly resettrimbatch_export_json: (a: number) => [number, number, number, number];
    readonly resettrimbatch_invalidate_result: (a: number) => void;
    readonly resettrimbatch_new: (a: number, b: number) => [number, number, number];
    readonly resettrimbatch_run: (a: number, b: number, c: number, d: any) => [number, number, number, number];
    readonly resettrimbatch_run_utf8: (a: number, b: number, c: number, d: any) => [number, number, number, number];
    readonly resettrimbatch_window_json: (a: number, b: any, c: any, d: any) => [number, number, number, number];
    readonly run: (a: number, b: number, c: any, d: any, e: any) => [number, number, number];
    readonly run_aircx: (a: number, b: number, c: any) => [number, number];
    readonly run_apar: (a: number, b: number, c: any, d: any, e: any, f: any, g: any) => [number, number, number];
    readonly run_economizer: (a: number, b: number, c: any) => [number, number, number, number];
    readonly run_reset_trim: (a: number, b: number, c: any) => [number, number, number, number];
    readonly run_schedule_runtime: (a: number, b: number, c: any) => [number, number];
    readonly run_screening: (a: number, b: number, c: any, d: any, e: any, f: any, g: any, h: any, i: any) => [number, number, number];
    readonly run_source: (a: number, b: number, c: any, d: any, e: any, f: any) => [number, number, number];
    readonly run_unitary_fcu: (a: number, b: number, c: any) => [number, number];
    readonly run_unitary_szvav: (a: number, b: number, c: any) => [number, number];
    readonly run_vpacc: (a: number, b: number, c: any) => [number, number];
    readonly source_utc_seconds: (a: any) => [number, number, number];
    readonly unitaryfcuresult_export_json: (a: number) => [number, number];
    readonly unitaryfcuresult_snapshot_json: (a: number) => [number, number];
    readonly unitaryfcuresult_window_json: (a: number, b: any, c: any) => [number, number, number, number];
    readonly unitaryszvavresult_export_json: (a: number) => [number, number];
    readonly unitaryszvavresult_snapshot_json: (a: number) => [number, number];
    readonly unitaryszvavresult_window_json: (a: number, b: any, c: any) => [number, number, number, number];
    readonly vpaccbatch_evaluate: (a: number, b: number, c: number) => [number, number];
    readonly vpaccbatch_new: (a: number, b: number, c: any) => [number, number, number];
    readonly vpaccbatch_run: (a: number, b: number, c: number, d: any) => [number, number];
    readonly __wbindgen_malloc: (a: number, b: number) => number;
    readonly __wbindgen_realloc: (a: number, b: number, c: number, d: number) => number;
    readonly __wbindgen_free: (a: number, b: number, c: number) => void;
    readonly __wbindgen_exn_store: (a: number) => void;
    readonly __externref_table_alloc: () => number;
    readonly __wbindgen_externrefs: WebAssembly.Table;
    readonly __externref_table_dealloc: (a: number) => void;
    readonly __wbindgen_start: () => void;
}

export type SyncInitInput = BufferSource | WebAssembly.Module;

/**
 * Instantiates the given `module`, which can either be bytes or
 * a precompiled `WebAssembly.Module`.
 *
 * @param {{ module: SyncInitInput }} module - Passing `SyncInitInput` directly is deprecated.
 *
 * @returns {InitOutput}
 */
export function initSync(module: { module: SyncInitInput } | SyncInitInput): InitOutput;

/**
 * If `module_or_path` is {RequestInfo} or {URL}, makes a request and
 * for everything else, calls `WebAssembly.instantiate` directly.
 *
 * @param {{ module_or_path: InitInput | Promise<InitInput> }} module_or_path - Passing `InitInput` directly is deprecated.
 *
 * @returns {Promise<InitOutput>}
 */
export default function __wbg_init (module_or_path?: { module_or_path: InitInput | Promise<InitInput> } | InitInput | Promise<InitInput>): Promise<InitOutput>;
