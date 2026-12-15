use std::{alloc::{GlobalAlloc,Layout,System},sync::atomic::{AtomicBool,AtomicUsize,Ordering},io::Read,time::Instant,collections::BTreeMap};
struct Counting;
static ACTIVE:AtomicBool=AtomicBool::new(false);
static ALLOCS:AtomicUsize=AtomicUsize::new(0);
static BYTES:AtomicUsize=AtomicUsize::new(0);
unsafe impl GlobalAlloc for Counting {
 unsafe fn alloc(&self,l:Layout)->*mut u8 {if ACTIVE.load(Ordering::Relaxed){ALLOCS.fetch_add(1,Ordering::Relaxed);BYTES.fetch_add(l.size(),Ordering::Relaxed);}unsafe{System.alloc(l)}}
 unsafe fn dealloc(&self,p:*mut u8,l:Layout){unsafe{System.dealloc(p,l)}}
 unsafe fn realloc(&self,p:*mut u8,l:Layout,n:usize)->*mut u8 {if ACTIVE.load(Ordering::Relaxed){ALLOCS.fetch_add(1,Ordering::Relaxed);BYTES.fetch_add(n,Ordering::Relaxed);}unsafe{System.realloc(p,l,n)}}
}
#[global_allocator]static A:Counting=Counting;
fn main(){
 let mut text=String::new();std::io::stdin().read_to_string(&mut text).unwrap();let fixture:serde_json::Value=serde_json::from_str(&text).unwrap();
 let mut reports=vec![];
 for f in fixture.as_array().unwrap(){
 let id=f["ruleId"].as_str().unwrap();let params:BTreeMap<String,serde_json::Value>=serde_json::from_value(f["params"].clone()).unwrap();let binding=&f["binding"];
 let columns=f["columns"].as_object().unwrap().iter().map(|(k,v)|(k.clone(),vec![v.clone();2000])).chain(std::iter::once(("equipment_id".into(),vec![binding["equipmentId"].clone();2000]))).collect();
 let input=oba_rules::apar::AparInput{timestamps:(0..2000).map(|r|serde_json::json!(1767225600.0+r as f64*60.0)).collect(),columns};
 let prepared=oba_rules::apar::PreparedAparInput::new(input);let mut runs=vec![];
 for i in 0..30 {ALLOCS.store(0,Ordering::Relaxed);BYTES.store(0,Ordering::Relaxed);ACTIVE.store(true,Ordering::Relaxed);let start=Instant::now();let output=prepared.evaluate(id,&params,binding).unwrap();let nanos=start.elapsed().as_nanos();ACTIVE.store(false,Ordering::Relaxed);assert_eq!(output.raw.len(),2000);if i>=5{runs.push(serde_json::json!({"nanos":nanos,"allocations":ALLOCS.load(Ordering::Relaxed),"allocatedBytes":BYTES.load(Ordering::Relaxed)}));}std::hint::black_box(output);}
 reports.push(serde_json::json!({"ruleId":id,"rows":2000,"warmups":5,"measured":25,"nativeEvaluations":30,"runs":runs}));
 }
 println!("{}",serde_json::to_string(&reports).unwrap());
}
