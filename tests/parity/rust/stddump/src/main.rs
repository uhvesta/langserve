#![feature(rustc_private)]
// Prints the public interface of the standard library, as the compiler has it, as Rust source.
extern crate rustc_driver; extern crate rustc_hir; extern crate rustc_interface; extern crate rustc_middle; extern crate rustc_span;
use rustc_hir::{def::{CtorKind, DefKind, Res}, def_id::{DefId, CrateNum}};
use rustc_middle::ty::{self, GenericArg, GenericArgKind, Ty, TyCtxt};
use std::collections::{BTreeMap, HashMap, HashSet, VecDeque};
use std::fmt::Write as _;

struct D<'tcx> { tcx: TyCtxt<'tcx>, path: HashMap<DefId, String>, seen: HashSet<DefId>, hidden: VecDeque<DefId>, out: String, allocator: Option<DefId>, sized: Option<DefId>, files: Vec<String> }

const SKIP_MODS: &[&str] = &["arch", "simd", "intrinsics", "core_arch", "backtrace_rs", "core_simd", "contracts", "autodiff", "offload", "ub_checks", "unsafe_binder", "pat", "profiling", "random", "bstr"];
const SKIP_TRAITS: &[&str] = &["StructuralPartialEq", "Freeze", "TrustedLen", "UnsafeUnpin", "AllocatorNightly", "CoerceUnsized", "DispatchFromDyn", "InPlaceIterable", "SourceIter", "FusedIterator", "Step", "UseCloned", "TrivialClone", "TrustedFused", "TrustedStep", "ZeroablePrimitive", "UnwindSafe", "RefUnwindSafe", "DerefPure", "PinCoerceUnsized", "ConstParamTy_", "BikeshedGuaranteedNoDrop", "Allocator", "AsyncDrop", "Receiver", "CloneToUninit", "TrustedRandomAccess", "TrustedRandomAccessNoCoerce", "NonZero"];
const HIDE_BOUNDS: &[&str] = &["MetaSized", "PointeeSized", "Destruct", "Tuple", "Freeze"];

impl<'tcx> D<'tcx> {
    fn collect(&mut self) {
        let std = self.tcx.crates(()).iter().copied().find(|c| self.tcx.crate_name(*c).as_str() == "std").unwrap();
        let mut q = VecDeque::from([(std.as_def_id(), "crate".to_string())]);
        self.path.insert(std.as_def_id(), "crate".into());
        while let Some((m, p)) = q.pop_front() {
            for c in self.tcx.module_children(m) {
                if !c.vis.is_public() { continue }
                let Some(d) = c.res.opt_def_id() else { continue };
                let n = c.ident.name.to_string();
                match c.res {
                    Res::Def(DefKind::Mod, _) => { if SKIP_MODS.contains(&n.as_str()) || self.path.contains_key(&d) { continue } let np = format!("{p}::{n}"); self.path.insert(d, np.clone()); q.push_back((d, np)) }
                    Res::Def(DefKind::Ctor(..), _) | Res::Def(DefKind::Variant, _) => {}
                    Res::Def(..) => { if !p.contains("prelude") { self.path.entry(d).or_insert(format!("{p}::{n}")); } }
                    _ => {}
                }
            }
        }
    }
    fn name(&mut self, d: DefId) -> String {
        if let Some(p) = self.path.get(&d) { return p.clone() }
        let n = format!("crate::hidden::{}", self.tcx.item_name(d));
        self.path.insert(d, n.clone()); self.hidden.push_back(d);
        n
    }
    fn is_alloc(&self, owner: DefId, name: rustc_span::Symbol) -> bool {
        let Some(a) = self.allocator else { return false };
        let mut o = Some(owner);
        while let Some(d) = o {
            for (c, _) in self.tcx.clauses_of(d).clauses { if let ty::ClauseKind::Trait(t) = c.kind().skip_binder() { if t.def_id() == a || self.tcx.item_name(t.def_id()).as_str() == "AllocatorNightly" { if let ty::Param(p) = t.self_ty().kind() { if p.name == name { return true } } } } }
            o = self.tcx.generics_of(d).parent;
        }
        false
    }
    fn args(&mut self, d: DefId, args: &[GenericArg<'tcx>], skip_self: bool, more: Vec<String>) -> String {
        let g = self.tcx.generics_of(d);
        let mut v = vec![];
        for (i, a) in args.iter().enumerate() {
            if skip_self && i == 0 { continue }
            if i >= g.count() { break }
            let p = g.param_at(i, self.tcx);
            if self.is_alloc(d, p.name) { continue }
            match a.kind() {
                GenericArgKind::Type(t) => {
                    if let ty::GenericParamDefKind::Type { has_default: true, .. } = p.kind { let df = self.tcx.type_of(p.def_id).instantiate(self.tcx, args).skip_norm_wip(); if df == t { continue } }
                    v.push(self.ty(t))
                }
                GenericArgKind::Const(c) => v.push(self.cst(c)),
                _ => {}
            }
        }
        v.extend(more);
        if v.is_empty() { String::new() } else { format!("<{}>", v.join(", ")) }
    }
    fn cst(&mut self, c: ty::Const<'tcx>) -> String {
        match c.kind() { ty::ConstKind::Param(p) => p.name.to_string(), _ => { let s = c.to_string(); let n: String = s.chars().take_while(|c| c.is_ascii_digit()).collect(); if !n.is_empty() { n } else if s == "true" || s == "false" { s } else { "_".into() } } }
    }
    fn trait_ref(&mut self, d: DefId, args: &[GenericArg<'tcx>], assoc: Vec<(String, String)>, skip_self: bool) -> String {
        let n = self.name(d);
        let last = n.rsplit("::").next().unwrap().to_string();
        if matches!(last.as_str(), "Fn" | "FnMut" | "FnOnce" | "AsyncFn" | "AsyncFnMut" | "AsyncFnOnce") {
            let i = if skip_self { 1 } else { 0 };
            if let Some(GenericArgKind::Type(t)) = args.get(i).map(|a| a.kind()) { if let ty::Tuple(ts) = t.kind() {
                let a: Vec<String> = ts.iter().map(|t| self.ty(t)).collect();
                let r = assoc.iter().find(|x| x.0 == "Output").map(|x| x.1.clone()).filter(|x| x != "()");
                return format!("{n}({}){}", a.join(", "), r.map(|r| format!(" -> {r}")).unwrap_or_default());
            } }
        }
        let more: Vec<String> = assoc.into_iter().map(|(a, b)| format!("{a} = {b}")).collect();
        let a = if skip_self { self.args(d, args, true, more) } else {
            let mut v = vec![]; for x in args { match x.kind() { GenericArgKind::Type(t) => v.push(self.ty(t)), GenericArgKind::Const(c) => v.push(self.cst(c)), _ => {} } } v.extend(more); if v.is_empty() { String::new() } else { format!("<{}>", v.join(", ")) } };
        format!("{n}{a}")
    }
    fn ty(&mut self, t: Ty<'tcx>) -> String {
        match *t.kind() {
            ty::Bool | ty::Char | ty::Int(_) | ty::Uint(_) | ty::Float(_) | ty::Str | ty::Never => t.to_string(),
            ty::Adt(a, args) => { let n = self.name(a.did()); let g = self.args(a.did(), args, false, vec![]); format!("{n}{g}") }
            ty::Foreign(d) => self.name(d),
            ty::Array(t, n) => { let t = self.ty(t); format!("[{t}; {}]", self.cst(n)) }
            ty::Slice(t) => format!("[{}]", self.ty(t)),
            ty::RawPtr(t, m) => format!("*{} {}", if m.is_mut() { "mut" } else { "const" }, self.ty(t)),
            ty::Ref(_, t, m) => { let s = self.ty(t); let s = if s.contains(" + ") && s.starts_with("dyn") { format!("({s})") } else { s }; format!("&{}{s}", if m.is_mut() { "mut " } else { "" }) }
            ty::FnPtr(s, h) => { let s = s.with(h).skip_binder(); let a: Vec<String> = s.inputs().iter().map(|t| self.ty(*t)).collect(); let o = s.output(); format!("fn({}){}", a.join(", "), if o.is_unit() { String::new() } else { format!(" -> {}", self.ty(o)) }) }
            ty::Dynamic(ps, ..) => {
                let mut assoc: Vec<(String, String)> = vec![]; let mut v = vec![];
                for p in ps.iter() { if let ty::ExistentialPredicate::Projection(p) = p.skip_binder() { if let ty::TermKind::Ty(t) = p.term.kind() { let n = self.tcx.item_name(p.def_id).to_string(); let t = self.ty(t); assoc.push((n, t)) } } }
                for p in ps.iter() { match p.skip_binder() { ty::ExistentialPredicate::Trait(t) => { let s = self.trait_ref(t.def_id, t.args, std::mem::take(&mut assoc), false); v.push(s) } ty::ExistentialPredicate::AutoTrait(d) => v.push(self.name(d)), _ => {} } }
                format!("dyn {}", v.join(" + "))
            }
            ty::Tuple(ts) => { let v: Vec<String> = ts.iter().map(|t| self.ty(t)).collect(); if v.len() == 1 { format!("({},)", v[0]) } else { format!("({})", v.join(", ")) } }
            ty::Param(p) => if p.name.as_str().starts_with("impl ") { format!("Impl{}", p.index) } else { p.name.to_string() },
            ty::Alias(..) => self.alias(t),
            _ => "_".into(),
        }
    }
    fn bounds(&mut self, d: DefId) -> Vec<String> {
        let cs: Vec<ty::Clause<'tcx>> = self.tcx.explicit_item_bounds(d).iter_identity_copied().map(|x| x.skip_norm_wip().0).collect();
        self.traits_of(&cs)
    }
    fn traits_of(&mut self, cs: &[ty::Clause<'tcx>]) -> Vec<String> {
        let mut b = vec![];
        for c in cs { if let ty::ClauseKind::Trait(tp) = c.kind().skip_binder() { if Some(tp.def_id()) == self.sized || HIDE_BOUNDS.contains(&self.tcx.item_name(tp.def_id()).as_str()) { continue }
            let mut asc = vec![];
            for c in cs { if let ty::ClauseKind::Projection(p) = c.kind().skip_binder() { if self.speaks(p.projection_term.trait_ref(self.tcx), tp.trait_ref) { if let ty::TermKind::Ty(t) = p.term.kind() { let t = self.ty(t); asc.push((self.tcx.item_name(p.def_id()).to_string(), t)) } } } }
            let s = self.trait_ref(tp.def_id(), tp.trait_ref.args, asc, true); b.push(s) } }
        b
    }
    fn alias(&mut self, t: Ty<'tcx>) -> String {
        let ty::Alias(_, a) = t.kind() else { return "_".into() };
        let d: DefId = match a.kind { ty::AliasTyKind::Projection { def_id } => def_id.into(), ty::AliasTyKind::Inherent { def_id } => def_id.into(), ty::AliasTyKind::Opaque { def_id } => def_id.into(), ty::AliasTyKind::Free { def_id } => def_id.into() };
        match self.tcx.def_kind(d) {
            DefKind::AssocTy => {
                if self.tcx.is_impl_trait_in_trait(d) { return "_".into() }
                let tr = self.tcx.parent(d);
                if !matches!(self.tcx.def_kind(tr), DefKind::Trait) { return "_".into() }
                let me = a.args.type_at(0); let n = self.tcx.item_name(d);
                let m = self.ty(me); let k = self.tcx.generics_of(tr).count(); let args: Vec<GenericArg<'tcx>> = a.args.iter().take(k).collect(); let tn = self.trait_ref(tr, &args, vec![], true);
                format!("<{m} as {tn}>::{n}")
            }
            DefKind::OpaqueTy => { let b = self.bounds(d); if b.is_empty() { "_".into() } else { format!("impl {}", b.join(" + ")) } }
            _ => "_".into(),
        }
    }
    fn generics(&mut self, d: DefId) -> (String, String) {
        let g = self.tcx.generics_of(d);
        let mut v = vec![]; let mut tps = vec![];
        for p in &g.own_params {
            if p.name.as_str() == "Self" && p.index == 0 { continue }
            match p.kind {
                ty::GenericParamDefKind::Lifetime => {}
                ty::GenericParamDefKind::Type { synthetic, has_default } => { if self.is_alloc(d, p.name) { continue } let n = if synthetic { format!("Impl{}", p.index) } else { p.name.to_string() }; tps.push(n.clone()); let df = if has_default { let t = self.tcx.type_of(p.def_id).instantiate_identity().skip_norm_wip(); format!(" = {}", self.ty(t)) } else { String::new() }; v.push(format!("{n}{df}")) }
                ty::GenericParamDefKind::Const { .. } => { let t = self.tcx.type_of(p.def_id).instantiate_identity().skip_norm_wip(); v.push(format!("const {}: {}", p.name, self.ty(t))) }
            }
        }
        let w = self.preds(d, &tps);
        (if v.is_empty() { String::new() } else { format!("<{}>", v.join(", ")) }, if w.is_empty() { String::new() } else { format!(" where {}", w.join(", ")) })
    }
    fn speaks(&self, p: ty::TraitRef<'tcx>, t: ty::TraitRef<'tcx>) -> bool {
        p == t || p.self_ty() == t.self_ty() && p.def_id != t.def_id && ty::Interner::supertrait_def_ids(self.tcx, t.def_id).any(|d| d == p.def_id)
    }
    fn preds(&mut self, d: DefId, tps: &[String]) -> Vec<String> {
        let ps = self.tcx.clauses_of(d).clauses;
        let mut assoc: Vec<(ty::TraitRef<'tcx>, String, String)> = vec![];
        for (c, _) in ps { if let ty::ClauseKind::Projection(p) = c.kind().skip_binder() { if let ty::TermKind::Ty(t) = p.term.kind() { let n = self.tcx.item_name(p.def_id()).to_string(); let ts = self.ty(t); let tr = p.projection_term.trait_ref(self.tcx); assoc.push((tr, n, ts)) } } }
        let mut order: Vec<String> = vec![]; let mut m: HashMap<String, Vec<String>> = HashMap::new(); let mut sized: HashSet<String> = HashSet::new();
        for (c, _) in ps {
            let ty::ClauseKind::Trait(t) = c.kind().skip_binder() else { continue };
            if t.polarity != ty::ClausePolarity::Positive || Some(t.def_id()) == self.allocator { continue }
            let s = self.ty(t.self_ty());
            if let ty::Param(p) = t.self_ty().kind() { if self.is_alloc(d, p.name) { continue } }
            if s == "Self" && matches!(self.tcx.def_kind(d), DefKind::Trait) { continue }
            if Some(t.def_id()) == self.sized { sized.insert(s); continue }
            if HIDE_BOUNDS.contains(&self.tcx.item_name(t.def_id()).as_str()) { continue }
            let a: Vec<(String, String)> = assoc.iter().filter(|x| self.speaks(x.0, t.trait_ref)).map(|x| (x.1.clone(), x.2.clone())).collect();
            let b = self.trait_ref(t.def_id(), t.trait_ref.args, a, true);
            if !m.contains_key(&s) { order.push(s.clone()) }
            let e = m.entry(s).or_default(); if !e.contains(&b) { e.push(b) }
        }
        for n in tps { if !sized.contains(n) { if !m.contains_key(n) { order.push(n.clone()) } m.entry(n.clone()).or_default().push("?Sized".into()) } }
        order.into_iter().map(|s| { let b = m[&s].join(" + "); format!("{s}: {b}") }).collect()
    }
    fn func(&mut self, d: DefId, vis: &str) -> Option<String> {
        let n = self.tcx.item_name(d);
        for p in &self.tcx.generics_of(d).own_params { if self.is_alloc(d, p.name) { return None } }
        let (g, w) = self.generics(d);
        let sig = self.tcx.fn_sig(d).instantiate_identity().skip_norm_wip().skip_binder();
        let has_self = self.tcx.opt_associated_item(d).map(|a| a.is_method()).unwrap_or(false);
        let me = self.me(d);
        let mut a = vec![];
        let names = self.tcx.fn_arg_idents(d).to_vec();
        let is_self = |t: Ty<'tcx>| matches!(t.kind(), ty::Param(p) if p.name.as_str() == "Self") || Some(t) == me;
        for (i, t) in sig.inputs().iter().enumerate() {
            if let ty::Param(p) = t.kind() { if self.is_alloc(d, p.name) { return None } }
            if i == 0 && has_self {
                let s = match t.kind() { _ if is_self(*t) => "self".into(), ty::Ref(_, u, m) if is_self(*u) => format!("&{}self", if m.is_mut() { "mut " } else { "" }), _ => format!("self: {}", self.ty(*t)) };
                a.push(s); continue
            }
            let nm = names.get(i).copied().flatten().map(|x| x.name.to_string()).filter(|x| !x.is_empty() && x != "_").unwrap_or(format!("a{i}"));
            a.push(format!("{nm}: {}", self.ty(*t)))
        }
        let r = if sig.output().is_unit() { String::new() } else { format!(" -> {}", self.ty(sig.output())) };
        let u = if sig.safety().is_unsafe() { "unsafe " } else { "" };
        let c = if self.tcx.is_const_fn(d) { "const " } else { "" };
        let c = if sig.c_variadic() { a.push("...".into()); c } else { c };
        Some(format!("{vis}{c}{u}fn {n}{g}({}){r}{w}", a.join(", ")))
    }
    /// Where `d` is declared, as the end of its line: `//@file:line`, the file by its number.
    fn at(&mut self, d: DefId) -> String {
        let sp = self.tcx.def_ident_span(d).unwrap_or_else(|| self.tcx.def_span(d));
        if sp.is_dummy() { return String::new() }
        let o = self.tcx.sess.source_map().lookup_char_pos(sp.lo());
        let f = o.file.name.prefer_local_unconditionally().to_string();
        let Some(f) = f.split("/library/").nth(1) else { return String::new() };
        let i = match self.files.iter().position(|x| x == f) { Some(i) => i, None => { self.files.push(f.to_string()); self.files.len() - 1 } };
        format!(" //@{i}:{}", o.line)
    }
    fn me(&self, d: DefId) -> Option<Ty<'tcx>> { let p = self.tcx.parent(d); if let DefKind::Impl { .. } = self.tcx.def_kind(p) { Some(self.tcx.type_of(p).instantiate_identity().skip_norm_wip()) } else { None } }
    fn item(&mut self, d: DefId, name: &str, ind: &str) {
        let k = self.tcx.def_kind(d);
        let mut o = String::new();
        let at = self.at(d);
        match k {
            DefKind::Struct | DefKind::Union | DefKind::Enum => {
                let (g, w) = self.generics(d); let a = self.tcx.adt_def(d);
                let kw = match k { DefKind::Struct => "struct", DefKind::Union => "union", _ => "enum" };
                let non = if a.is_variant_list_non_exhaustive() || k != DefKind::Enum && a.non_enum_variant().is_field_list_non_exhaustive() { "#[non_exhaustive] " } else { "" };
                if k == DefKind::Enum {
                    let mut vs = vec![];
                    for v in a.variants() { let f = self.fields(v, true); vs.push(format!("{}{f}", v.name)) }
                    let _ = writeln!(o, "{ind}{non}pub enum {name}{g}{w} {{ {} }}{at}", vs.join(", "));
                } else {
                    let v = a.non_enum_variant(); let f = self.fields(v, false);
                    if f.starts_with('(') || f.is_empty() { let _ = writeln!(o, "{ind}{non}pub {kw} {name}{g}{f}{w};{at}"); } else { let _ = writeln!(o, "{ind}{non}pub {kw} {name}{g}{w}{f}{at}"); }
                }
            }
            DefKind::Trait => {
                let (g, w) = self.generics(d);
                let cs: Vec<ty::Clause<'tcx>> = self.tcx.explicit_super_clauses_of(d).iter_identity_copied().map(|x| x.skip_norm_wip().0).filter(|c| match c.kind().skip_binder() { ty::ClauseKind::Trait(t) => t.self_ty().is_param(0), _ => true }).collect();
                let sup = self.traits_of(&cs);
                let au = if self.tcx.trait_is_auto(d) { "auto " } else { "" };
                let _ = writeln!(o, "{ind}pub {au}trait {name}{g}{}{w} {{{at}", if sup.is_empty() { String::new() } else { format!(": {}", sup.join(" + ")) });
                for it in self.tcx.associated_items(d).in_definition_order().copied().collect::<Vec<_>>() { let df = it.defaultness(self.tcx).has_value(); let at = self.at(it.def_id); match it.kind {
                    ty::AssocKind::Fn { .. } => { if let Some(s) = self.func(it.def_id, "") { let _ = writeln!(o, "{ind} {s}{}{at}", if df { " {}" } else { ";" }); } }
                    ty::AssocKind::Type { .. } => { if it.is_impl_trait_in_trait() { continue } let (g, _) = self.generics(it.def_id); let b = self.bounds(it.def_id); let _ = writeln!(o, "{ind} type {}{g}{};{at}", it.name(), if b.is_empty() { String::new() } else { format!(": {}", b.join(" + ")) }); }
                    ty::AssocKind::Const { .. } => { let t = self.tcx.type_of(it.def_id).instantiate_identity().skip_norm_wip(); let t = self.ty(t); let _ = writeln!(o, "{ind} const {}: {t}{};{at}", it.name(), if df { " = 0" } else { "" }); }
                } }
                let _ = writeln!(o, "{ind}}}");
            }
            DefKind::Fn => { if let Some(s) = self.func(d, "pub ") { let _ = writeln!(o, "{ind}{s};{at}"); } }
            DefKind::TyAlias => { let (g, _) = self.generics(d); let t = self.tcx.type_of(d).instantiate_identity().skip_norm_wip(); let t = self.ty(t); let _ = writeln!(o, "{ind}pub type {name}{g} = {t};{at}"); }
            DefKind::Const { .. } | DefKind::Static { .. } => { let t = self.tcx.type_of(d).instantiate_identity().skip_norm_wip(); let t = self.ty(t); let _ = writeln!(o, "{ind}pub {} {name}: {t} = 0;{at}", if matches!(k, DefKind::Const { .. }) { "const" } else { "static" }); }
            DefKind::Macro(ks) => { if ks.contains(rustc_hir::def::MacroKinds::BANG) { let _ = writeln!(o, "{ind}pub macro {name} {{}}{at}"); } }
            DefKind::ForeignTy => { let _ = writeln!(o, "{ind}pub struct {name} {{ _private: _ }}{at}"); }
            _ => {}
        }
        self.out.push_str(&o);
    }
    fn fields(&mut self, v: &ty::VariantDef, is_enum: bool) -> String {
        let mut fs = vec![]; let mut hid = false;
        for f in &v.fields { let pb = is_enum || f.vis.is_public(); if pb { let t = self.tcx.type_of(f.did).instantiate_identity().skip_norm_wip(); let t = self.ty(t); fs.push((f.name.to_string(), t, true)) } else { hid = true; fs.push((f.name.to_string(), "_".into(), false)) } }
        match v.ctor_kind() {
            Some(CtorKind::Const) => String::new(),
            Some(CtorKind::Fn) => format!("({})", fs.iter().map(|(_, t, p)| if is_enum { t.clone() } else if *p { format!("pub {t}") } else { "_".into() }).collect::<Vec<_>>().join(", ")),
            None => { let mut v: Vec<String> = fs.iter().filter(|x| x.2).map(|(n, t, _)| format!("{}{n}: {t}", if is_enum { "" } else { "pub " })).collect(); if hid { v.push("_private: _".into()) } format!(" {{ {} }}", v.join(", ")) }
        }
    }
    fn walk(&mut self, m: DefId, ind: usize) {
        let pad = " ".repeat(ind);
        let me = self.path[&m].clone();
        for c in self.tcx.module_children(m).iter() {
            if !c.vis.is_public() { continue }
            let Some(d) = c.res.opt_def_id() else { continue };
            let n = c.ident.name.to_string();
            let Res::Def(k, _) = c.res else { continue };
            if matches!(k, DefKind::Ctor(..)) || k == DefKind::Mod && SKIP_MODS.contains(&n.as_str()) { continue }
            if k == DefKind::Variant { let e = self.tcx.parent(d); let p = self.name(e); let _ = writeln!(self.out, "{pad}pub use {p}::{n};"); continue }
            if let DefKind::Macro(ks) = k { if !ks.contains(rustc_hir::def::MacroKinds::BANG) { continue } }
            let Some(p) = self.path.get(&d).cloned() else { continue };
            let here = format!("{me}::{n}");
            if p != here { let l = p.rsplit("::").next().unwrap(); let _ = writeln!(self.out, "{pad}pub use {p}{};", if l == n { String::new() } else { format!(" as {n}") }); continue }
            if !self.seen.insert(d) { continue }
            if k == DefKind::Mod {
                let f = self.tcx.sess.source_map().span_to_filename(self.tcx.def_span(d)).prefer_local_unconditionally().to_string();
                let sp = f.split("/library/").nth(1).unwrap_or("").to_string();
                if !sp.is_empty() { let _ = writeln!(self.out, "{pad}#[path = \"{sp}\"]"); }
                let _ = writeln!(self.out, "{pad}pub mod {n} {{"); self.walk(d, ind + 1); let _ = writeln!(self.out, "{pad}}}");
            } else { self.item(d, &n, &pad) }
        }
    }
    fn impls(&mut self) {
        let mut blocks: Vec<String> = vec![];
        let crates: Vec<CrateNum> = self.tcx.crates(()).iter().copied().filter(|c| matches!(self.tcx.crate_name(*c).as_str(), "core" | "alloc" | "std")).collect();
        let mut ints: BTreeMap<String, Vec<String>> = BTreeMap::new(); let mut marks: HashMap<String, String> = HashMap::new();
        let mut done = HashSet::new();
        let mut adts: Vec<DefId> = self.path.keys().copied().collect(); adts.sort_by_key(|d| (d.krate.as_u32(), d.index.as_u32()));
        let mut inh: Vec<DefId> = vec![];
        let mut simp: Vec<rustc_middle::ty::fast_reject::SimplifiedType> = vec![];
        for d in adts {
            if matches!(self.tcx.def_kind(d), DefKind::Struct | DefKind::Enum | DefKind::Union) { inh.extend(self.tcx.inherent_impls(d)); simp.push(rustc_middle::ty::fast_reject::SimplifiedType::Adt(d)) }
            // `impl dyn Any`.
            if matches!(self.tcx.def_kind(d), DefKind::Trait) { inh.extend(self.tcx.inherent_impls(d)); simp.push(rustc_middle::ty::fast_reject::SimplifiedType::Trait(d)) }
        }
        { use rustc_middle::ty::fast_reject::SimplifiedType as S; use rustc_middle::ty::Mutability::*;
          simp.extend([S::Bool, S::Char, S::Str, S::Array, S::Slice, S::Never, S::Ptr(Mut), S::Ptr(Not), S::Ref(Mut), S::Ref(Not)]);
          for i in [ty::IntTy::I8, ty::IntTy::I16, ty::IntTy::I32, ty::IntTy::I64, ty::IntTy::I128, ty::IntTy::Isize] { simp.push(S::Int(i)) }
          for i in [ty::UintTy::U8, ty::UintTy::U16, ty::UintTy::U32, ty::UintTy::U64, ty::UintTy::U128, ty::UintTy::Usize] { simp.push(S::Uint(i)) }
          for i in [ty::FloatTy::F32, ty::FloatTy::F64] { simp.push(S::Float(i)) } }
        for s in simp { inh.extend(self.tcx.incoherent_impls(s)) }
        for i in inh {
            if !done.insert(i) { continue }
            let t = self.tcx.type_of(i).instantiate_identity().skip_norm_wip(); let me = self.ty(t);
            let (g, w) = self.generics(i);
            let mut items = vec![];
            for it in self.tcx.associated_items(i).in_definition_order().copied().collect::<Vec<_>>() { if !self.tcx.visibility(it.def_id).is_public() { continue } let at = self.at(it.def_id); match it.kind {
                ty::AssocKind::Fn { .. } => if let Some(s) = self.func(it.def_id, "pub ") { items.push(format!("{s};{at}")) },
                ty::AssocKind::Const { .. } => { let t = self.tcx.type_of(it.def_id).instantiate_identity().skip_norm_wip(); let t = self.ty(t); items.push(format!("pub const {}: {t} = 0;{at}", it.name())) }
                _ => {}
            } }
            if items.is_empty() { continue }
            if INTS.contains(&me.as_str()) || matches!(me.as_str(), "f32" | "f64") {
                let k = if me.starts_with('f') { "float" } else { "int" };
                for x in items { let (x, m) = x.split_once(" //@").map(|(a, b)| (a.to_string(), b.to_string())).unwrap_or((x.clone(), String::new())); let y = replace_word(&x, &me, "Self"); marks.entry(y.clone()).or_insert(m); ints.entry(format!("{k}\u{1}{y}")).or_default().push(me.clone()) }
                continue
            }
            blocks.push(format!("impl{g} {me}{w} {{\n{}\n}}", items.iter().map(|x| format!(" {x}")).collect::<Vec<_>>().join("\n")));
        }
        let mut timpl: BTreeMap<String, Vec<String>> = BTreeMap::new(); let mut torder = vec![];
        for c in crates { for &i in self.tcx.trait_impls_in_crate(c) {
            let h = self.tcx.impl_trait_header(i); let tr = h.trait_ref.instantiate_identity().skip_norm_wip();
            let tn = self.tcx.item_name(tr.def_id).to_string();
            if !self.path.contains_key(&tr.def_id) || SKIP_TRAITS.contains(&tn.as_str()) { continue }
            if let ty::Adt(a, _) = tr.self_ty().kind() { if !self.path.contains_key(&a.did()) { continue } }
            let before = self.hidden.len();
            let me = self.ty(tr.self_ty());
            let t = self.trait_ref(tr.def_id, tr.args, vec![], true);
            let td = self.tcx.def_path_str(tr.def_id);
            let prim = |s: &str| { let s = s.trim_start_matches('&'); INTS.contains(&s) || matches!(s, "f32" | "f64" | "bool" | "char") };
            let bad = |s: &str| s.contains("f16") || s.contains("f128") || s.contains("::arch::") || s.contains("Simd") || s.contains("Mask<");
            // Operators on numbers are the checker's own.
            if bad(&me) || bad(&t) || prim(&me) && (td.starts_with("std::ops::") || td.starts_with("core::ops::") || td.starts_with("std::cmp::")) { while self.hidden.len() > before { let h = self.hidden.pop_back().unwrap(); self.path.remove(&h); } continue }
            let (g, w) = self.generics(i);
            let mut items = vec![];
            for it in self.tcx.associated_items(i).in_definition_order().copied().collect::<Vec<_>>() { if let ty::AssocKind::Type { .. } = it.kind { if it.is_impl_trait_in_trait() { continue } let t = self.tcx.type_of(it.def_id).instantiate_identity().skip_norm_wip(); let (g, _) = self.generics(it.def_id); let t = self.ty(t); items.push(format!("type {}{g} = {t};", it.name())) } }
            let neg = if h.polarity == ty::ImplPolarity::Negative { "!" } else { "" };
            let s = format!("impl{g} {neg}{t} for {me}{w} {{{}}}", if items.is_empty() { String::new() } else { format!(" {} ", items.join(" ")) });
            let gen = if INTS.contains(&me.as_str()) { "int" } else if matches!(me.as_str(), "f32" | "f64") { "float" } else { "" };
            if gen.is_empty() { blocks.push(s) } else { let k = replace_word(&s, &me, gen); let e = timpl.entry(k.clone()).or_default(); if e.is_empty() { torder.push(k) } e.push(s) }
        } }
        for k in torder { let v = &timpl[&k]; if v.len() == 12 || k.contains("for float") && v.len() == 2 { blocks.push(k) } else { blocks.extend(v.iter().cloned()) } }
        let mut per: BTreeMap<String, Vec<String>> = BTreeMap::new();
        for (k, v) in ints { let (ty, s) = k.split_once('\u{1}').unwrap(); if v.len() == 12 || ty == "float" && v.len() == 2 { per.entry(ty.into()).or_default().push(s.into()) } else { for t in v { per.entry(t).or_default().push(s.into()) } } }
        for (t, v) in per { blocks.push(format!("impl {t} {{\n{}\n}}", v.iter().map(|x| format!(" {x}{}", marks.get(x).filter(|m| !m.is_empty()).map(|m| format!(" //@{m}")).unwrap_or_default())).collect::<Vec<_>>().join("\n"))) }
        for b in blocks { self.out.push_str(&b); self.out.push('\n') }
    }
}
const INTS: &[&str] = &["i8", "i16", "i32", "i64", "i128", "isize", "u8", "u16", "u32", "u64", "u128", "usize"];
fn replace_word(s: &str, a: &str, b: &str) -> String { let mut o = String::new(); let mut w = String::new(); for c in s.chars() { if c.is_alphanumeric() || c == '_' { w.push(c) } else { o.push_str(if w == a { b } else { &w }); w.clear(); o.push(c) } } o.push_str(if w == a { b } else { &w }); o }

struct C;
impl rustc_driver::Callbacks for C {
    fn after_analysis<'tcx>(&mut self, _: &rustc_interface::interface::Compiler, tcx: TyCtxt<'tcx>) -> rustc_driver::Compilation {
        let mut d = D { tcx, path: HashMap::new(), seen: HashSet::new(), hidden: VecDeque::new(), out: String::new(), allocator: None, sized: tcx.lang_items().sized_trait(), files: vec![] };
        d.collect();
        d.allocator = d.path.iter().find(|(_, p)| p.ends_with("alloc::Allocator")).map(|x| *x.0);
        let std = tcx.crates(()).iter().copied().find(|c| tcx.crate_name(*c).as_str() == "std").unwrap();
        d.walk(std.as_def_id(), 0);
        d.impls();
        d.out.push_str("pub mod hidden {\n");
        while let Some(h) = d.hidden.pop_front() { let n = tcx.item_name(h).to_string(); d.item(h, &n, " ") }
        d.out.push_str("}\n");
        for f in std::mem::take(&mut d.files) { d.out.push_str(&format!("//@@{f}\n")) }
        std::fs::write(std::env::var("OUT").unwrap(), d.out).unwrap();
        rustc_driver::Compilation::Stop
    }
}
fn main() { let mut a: Vec<String> = std::env::args().collect(); a.push("--sysroot".into()); a.push(std::env::var("DRV_SYSROOT").unwrap()); rustc_driver::run_compiler(&a, &mut C); }
