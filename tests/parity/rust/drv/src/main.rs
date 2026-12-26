#![feature(rustc_private)]
extern crate rustc_ast; extern crate rustc_driver; extern crate rustc_hir; extern crate rustc_interface; extern crate rustc_middle; extern crate rustc_span;
use rustc_hir as hir;
use rustc_hir::{def::{DefKind, Res}, def_id::DefId, intravisit::{self, Visitor}, HirId};
use rustc_middle::ty::{self, TyCtxt, TypeckResults};
use rustc_span::{Span, symbol::Ident};
use std::fmt::Write as _;

struct V<'tcx> { tcx: TyCtxt<'tcx>, tables: Option<&'tcx TypeckResults<'tcx>>, out: String }

impl<'tcx> V<'tcx> {
    fn at(&self, sp: Span) -> Option<(String, u32)> {
        if sp.is_dummy() { return None }
        let o = self.tcx.sess.source_map().lookup_byte_offset(sp.lo());
        let n = o.sf.name.prefer_local_unconditionally().to_string();
        let n = if n.starts_with('/') || n.starts_with('<') { n } else { format!("{}/{}", std::env::current_dir().unwrap().display(), n) };
        // Counted in the file as it is: the compiler counts without the CR of CRLF.
        Some((n, o.sf.original_relative_byte_pos(sp.lo()).0))
    }
    fn emit(&mut self, id: Ident, kind: &str, def: Option<Span>, ty: String) {
        if id.span.from_expansion() || id.span.is_dummy() { return }
        let Some((f, p)) = self.at(id.span) else { return };
        let (df, dp) = match def { Some(s) if s.from_expansion() => ("<macro>".into(), 0), Some(s) => self.at(s).unwrap_or(("<none>".into(), 0)), None => ("<none>".into(), 0) };
        let _ = writeln!(self.out, "{f}\t{p}\t{kind}\t{df}\t{dp}\t{}\t{}", ty.replace(['\n', '\t'], " "), id.name);
    }
    fn def(&mut self, id: Ident, d: DefId, ty: String) {
        let mut d = d;
        let k = self.tcx.def_kind(d);
        if let DefKind::Ctor(..) = k { d = self.tcx.parent(d) }
        let sp = self.tcx.def_ident_span(d).unwrap_or_else(|| self.tcx.def_span(d));
        let k = format!("{:?}|{}", k, ty::print::with_no_trimmed_paths!(self.tcx.def_path_str(d))).replace(['\n', '\t', ' '], "");
        self.emit(id, &k, Some(sp), ty);
    }
    fn res(&mut self, id: Ident, r: Res, ty: String) {
        match r {
            Res::Def(DefKind::Mod, d) => { if let Some(l) = d.as_local() { let sp = if l.to_def_id().is_crate_root() { Some(self.tcx.def_span(d)) } else { self.tcx.def_ident_span(d) }; self.emit(id, "Mod", sp, ty) } else { self.emit(id, "Mod", None, ty) } }
            Res::Def(_, d) => self.def(id, d, ty),
            Res::Local(h) => { let sp = self.tcx.hir_node(h).ident().map(|i| i.span).unwrap_or(match self.tcx.hir_node(h) { hir::Node::Pat(p) => if let hir::PatKind::Binding(_, _, i, _) = p.kind { i.span } else { p.span }, _ => self.tcx.hir_span(h) }); self.emit(id, "Local", Some(sp), ty) }
            Res::PrimTy(_) => self.emit(id, "Prim", None, ty),
            Res::SelfTyParam { .. } | Res::SelfTyAlias { .. } | Res::SelfCtor(_) => self.emit(id, "SelfTy", None, ty),
            Res::Err => self.emit(id, "Err", None, ty),
            _ => self.emit(id, "Other", None, ty),
        }
    }
    fn ety(&self, h: HirId) -> String { self.tables.and_then(|t| t.node_type_opt(h).map(|y| (t.hir_owner.to_def_id(), y))).map(|(o, y)| self.show(o, y)).unwrap_or_default() }
    /// A type as the compiler writes it. The signature of a function is worked out: left alone it says
    /// `<X as Future>::Output` of what is known.
    fn show(&self, o: DefId, y: ty::Ty<'tcx>) -> String {
        if let ty::FnDef(d, _) = y.kind() {
            let sig = y.fn_sig(self.tcx);
            let env = ty::TypingEnv::non_body_analysis(self.tcx, o);
            if let Ok(s) = self.tcx.try_normalize_erasing_regions(env, ty::Unnormalized::new(sig)) { return ty::print::with_no_trimmed_paths!(format!("{s} {{{}}}", self.tcx.def_path_str(*d))) }
        }
        ty::print::with_no_trimmed_paths!(y.to_string())
    }
}

impl<'tcx> Visitor<'tcx> for V<'tcx> {
    type NestedFilter = rustc_middle::hir::nested_filter::All;
    fn maybe_tcx(&mut self) -> TyCtxt<'tcx> { self.tcx }
    fn visit_nested_body(&mut self, b: hir::BodyId) {
        let old = self.tables.replace(self.tcx.typeck_body(b));
        let body = self.tcx.hir_body(b);
        self.visit_body(body);
        self.tables = old;
    }
    fn visit_path(&mut self, p: &hir::Path<'tcx>, id: HirId) {
        let n = p.segments.len();
        for (i, s) in p.segments.iter().enumerate() {
            let ty = if i + 1 == n { self.ety(id) } else { String::new() };
            self.res(s.ident, if i + 1 == n { p.res } else { s.res }, ty);
        }
        intravisit::walk_path(self, p)
    }
    fn visit_item(&mut self, i: &'tcx hir::Item<'tcx>) { let o = self.tables.take(); intravisit::walk_item(self, i); self.tables = o; }
    fn visit_impl_item(&mut self, i: &'tcx hir::ImplItem<'tcx>) { let o = self.tables.take(); intravisit::walk_impl_item(self, i); self.tables = o; }
    fn visit_trait_item(&mut self, i: &'tcx hir::TraitItem<'tcx>) { let o = self.tables.take(); intravisit::walk_trait_item(self, i); self.tables = o; }
    fn visit_foreign_item(&mut self, i: &'tcx hir::ForeignItem<'tcx>) { let o = self.tables.take(); intravisit::walk_foreign_item(self, i); self.tables = o; }
    fn visit_use(&mut self, t: &'tcx hir::UseTree<'tcx>, _: HirId, _: rustc_hir::def_id::LocalDefId) {
        let p = t.prefix;
        let n = p.segments.len();
        for (i, s) in p.segments.iter().enumerate() {
            if i + 1 < n { self.res(s.ident, s.res, String::new()) }
            else if let Some(r) = p.res.present_items().next() { self.res(s.ident, r, String::new()) }
        }
        if let hir::UseKind::Nested { items } = t.kind { for (u, h, d) in items { self.visit_use(u, *h, *d) } }
    }
    fn visit_qpath(&mut self, q: &'tcx hir::QPath<'tcx>, id: HirId, sp: Span) {
        if let (hir::QPath::TypeRelative(_, s), Some(t)) = (q, self.tables) {
            let r = t.qpath_res(q, id);
            let ty = self.ety(id);
            self.res(s.ident, r, ty);
        }
        intravisit::walk_qpath(self, q, id);
        let _ = sp;
    }
    fn visit_expr(&mut self, e: &'tcx hir::Expr<'tcx>) {
        if let Some(t) = self.tables {
            match e.kind {
                hir::ExprKind::MethodCall(s, ..) => if let Some(d) = t.type_dependent_def_id(e.hir_id) { let ty = self.ety(e.hir_id); self.def(s.ident, d, ty) },
                hir::ExprKind::Field(b, id) => {
                    let bt = t.expr_ty_adjusted(b).peel_refs();
                    let ty = self.ety(e.hir_id);
                    if let (ty::Adt(a, _), Some(i)) = (bt.kind(), t.opt_field_index(e.hir_id)) { if a.is_struct() || a.is_union() { let f = &a.non_enum_variant().fields[i]; self.def(id, f.did, ty) } }
                }
                hir::ExprKind::Struct(q, fs, _) => {
                    if let ty::Adt(a, _) = t.expr_ty(e).kind() {
                        let v = a.variant_of_res(t.qpath_res(q, e.hir_id));
                        for f in fs { if let Some(i) = t.opt_field_index(f.hir_id) { if !f.is_shorthand { let ty = self.ety(f.expr.hir_id); self.def(f.ident, v.fields[i].did, ty) } } }
                    }
                }
                _ => {}
            }
        }
        intravisit::walk_expr(self, e)
    }
    fn visit_pat(&mut self, p: &'tcx hir::Pat<'tcx>) {
        if let Some(t) = self.tables {
            match p.kind {
                hir::PatKind::Binding(_, h, id, _) => { let sp = match self.tcx.hir_node(h) { hir::Node::Pat(q) => if let hir::PatKind::Binding(_, _, i, _) = q.kind { i.span } else { id.span }, _ => id.span }; let ty = self.ety(p.hir_id); self.emit(id, "Local", Some(sp), ty) }
                hir::PatKind::Struct(ref q, fs, _) => {
                    if let ty::Adt(a, _) = t.pat_ty(p).kind() {
                        let v = a.variant_of_res(t.qpath_res(q, p.hir_id));
                        for f in fs { if let Some(i) = t.opt_field_index(f.hir_id) { if !f.is_shorthand { self.def(f.ident, v.fields[i].did, String::new()) } } }
                    }
                }
                _ => {}
            }
        }
        intravisit::walk_pat(self, p)
    }
}

struct C;
impl rustc_driver::Callbacks for C {
    fn after_analysis<'tcx>(&mut self, _: &rustc_interface::interface::Compiler, tcx: TyCtxt<'tcx>) -> rustc_driver::Compilation {
        let mut v = V { tcx, tables: None, out: String::new() };
        tcx.hir_walk_toplevel_module(&mut v);
        if let Ok(d) = std::env::var("DRV_OUT") {
            let n = format!("{d}/{}-{}.tsv", tcx.crate_name(rustc_hir::def_id::LOCAL_CRATE), std::process::id());
            std::fs::write(n, v.out).unwrap();
        }
        rustc_driver::Compilation::Continue
    }
}

fn main() {
    let mut a: Vec<String> = std::env::args().collect();
    // As a workspace wrapper the first argument is rustc's own path.
    if a.len() > 1 && a[1].ends_with("rustc") { a.remove(1); }
    if !a.iter().any(|x| x == "--sysroot") { a.push("--sysroot".into()); a.push(std::env::var("DRV_SYSROOT").unwrap()); }
    rustc_driver::run_compiler(&a, &mut C);
}
