---
name: cpp-object-oriented-design
description: Use when deciding whether and how to use inheritance and runtime polymorphism in C++. Covers composition versus inheritance, virtual dispatch cost and devirtualization, abstract interfaces, CRTP boundaries, rule-of-three modernization, hierarchy depth control. Not for generic polymorphism via templates (see cpp-templates-and-concepts), type erasure and DI patterns (see cpp-design-patterns), vtable ABI details (see cpp-abi-and-binary-compatibility).
---

# C++ Object-Oriented Design

## Scope
In: whether a design needs runtime polymorphism at all, composition-versus-inheritance decisions, abstract interface design, virtual destructor and copy-control rules for bases, virtual dispatch cost and devirtualization opportunities, CRTP boundaries, hierarchy depth limits.
Out (see other skills): template and concept-based static polymorphism → cpp-templates-and-concepts; type erasure, strategy, factory and DI structure → cpp-design-patterns; vtable layout and ABI stability of shipped classes → cpp-abi-and-binary-compatibility; value-type copy and move design → cpp-value-semantics-and-initialization; ownership of polymorphic objects → cpp-raii-and-ownership; measuring dispatch cost → cpp-benchmarking.

## Workflow
1. **Demand a substitution site before any base class**: name the code that holds a base pointer or reference and calls through it without knowing the concrete type. No such caller exists or is planned → compose or use free functions; do not create the hierarchy.
2. **Test substitutability** (Liskov): every derived object must satisfy the base's postconditions. If a subclass would override a virtual to throw "unsupported", weaken a precondition, or return `nullopt` where the base promises a value, that is composition pretending to be inheritance — contain the differing part as a member or strategy instead.
3. **Design the abstract interface** from the table below: behavior only, pure virtual destructor, no data, no `operator` overloads, no default arguments on virtuals. If the base needs shared state, it is a policy or a member, not a parent.
4. **Choose the dispatch mechanism by when the set of types is known**: closed at compile time → CRTP or templates → cpp-templates-and-concepts; open at runtime (plugins, user extensions) → virtual functions; unknown → start with plain functions and add indirection only when a second implementation actually appears.
5. **Budget the dispatch cost, don't guess it**: a virtual call is an indirect jump that blocks inlining; it is free in cold code and expensive in tight loops. Before restructuring for speed, try `final`, moving hot leaf types out of the hierarchy, and enabling LTO; confirm any claimed cost with measurement → cpp-benchmarking.
6. **Modernize rule-of-three to rule-of-zero**: bases hold no raw resources; if a base must own something, it declares copy and move as `= delete` or routes them through a correct virtual clone → cpp-raii-and-ownership. Never rely on the implicit copy of a polymorphic base.
7. **Cap hierarchy depth** at three levels below any framework root; deeper trees signal missing composition. Flatten by extracting the varying behavior into a member strategy → cpp-design-patterns.
8. **Verify**: every base has at least one call site that uses only the base interface, no derived class overrides a virtual to disable it, `dynamic_cast` appears nowhere outside documented downcast seams, and each leaf is `final` unless extension is intended.

## Composition versus inheritance
| Signal | Verdict |
|---|---|
| Caller stores `Base*`/`Base&` and must stay open to new types | inheritance, interface style |
| "has-a" with a fixed set of alternatives known at compile time | member, variant, or template parameter → cpp-templates-and-concepts |
| Derived class reuses protected helpers but is never substituted | private composition or a free helper; never inherit for code reuse |
| Derived overrides a virtual to throw or return "not supported" | broken Liskov — split the interface or compose |
| Inheriting from a concrete class with no virtual destructor | never; contain it or wrap it |

## Abstract interface rules
| Element | Rule |
|---|---|
| Destructor | `virtual ~Base() = default;` (or protected non-virtual for value-semantics wrappers) — deleting through a base without it is UB |
| Data members | none in the interface; state belongs in leaves or a shared implementation type |
| Virtuals | pure by default; a defaulted virtual body is for hooks, not convenience |
| Default arguments | never on virtuals — they bind statically and silently disagree |
| `override`/`final` | `override` always; `final` on every leaf unless extension is intended — it also enables devirtualization |
| `dynamic_cast` | a smell outside serialization and test seams; redesign the interface to carry the needed query |

## Dispatch cost and devirtualization
```cpp
struct Renderer {                      // open interface: plugins load at runtime
    virtual ~Renderer() = default;
    virtual void draw(const Frame&) = 0;
};
struct GpuRenderer final : Renderer {  // final: compiler may devirtualize
    void draw(const Frame&) override;  // known calls here can inline
};
```
Devirtualization fires when the compiler can prove the dynamic type: `final` classes, local or `unique_ptr`-owned objects, whole-program/LTO builds, and profile-guided speculation. A virtual call costs roughly an indirect jump (a few nanoseconds, worse when the branch predictor misses); it matters in per-element loops, where the fix is hoisting the call out (batch the operation into one virtual call per batch) rather than deleting the hierarchy.

## CRTP boundaries
Use CRTP when the set of derived types is closed and known at compile time, and you want static polymorphism without dispatch: mixins, fluent interfaces, counter/policy injection. Stop at CRTP when (a) containers of heterogeneous objects are needed, (b) the type set must grow without recompiling users, or (c) errors turn into template instantiation walls — each is a signal to switch to virtuals or to formalize constraints → cpp-templates-and-concepts. Never expose CRTP bases in a public API you version; the derived type is part of every signature.

## Rules
- Never create a base class without at least one call site that uses only its interface.
- Never give a polymorphic base a non-virtual public destructor or implicit copy that slices through a base value.
- Never override a virtual to throw "unsupported" or weaken a base postcondition; that design point is composition.
- Never inherit from a class not designed as a base (no virtual destructor, undocumented inheritance policy).
- Never use `dynamic_cast` chains as dispatch; add the missing virtual instead, except at documented seams.
- Prefer `final` on every leaf class; it documents intent and hands the compiler a devirtualization.
- Prefer one virtual call per batch over one per element in hot loops; measure before restructuring → cpp-benchmarking.
- Never let an inheritance chain exceed three levels without a written justification in the code.

## Done when
- Every abstract base has a named substitution site (file and function) where callers use only the base interface.
- No derived class overrides a virtual to disable it or violate the base contract; `grep` for `throw.*not supported` in overrides is empty.
- Every polymorphic base has a virtual (or protected non-virtual, by design) destructor, no data members, and every leaf is `final` or documented as extensible.
- No hierarchy exceeds three levels, and each base's copy and move operations are deleted or provably correct.
- Every CRTP use has a stated reason (closed set, no dispatch budget); no CRTP type appears in a versioned public signature.
- Any claimed virtual-dispatch performance fix is backed by a benchmark comparing before and after → cpp-benchmarking.
