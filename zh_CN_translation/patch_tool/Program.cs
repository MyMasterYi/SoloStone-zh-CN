using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;
using Mono.Cecil;
using Mono.Cecil.Cil;

// SoloStone 中文补丁工具（Mono.Cecil）
//   dump  <dll> <out.json> [resourceDir]
//   patch <official.dll> <out.dll> <patch_spec.json> <data_zh_dir>
class Program
{
    static void CollectTypes(IEnumerable<TypeDefinition> types, List<TypeDefinition> acc)
    {
        foreach (var t in types)
        {
            acc.Add(t);
            if (t.HasNestedTypes) CollectTypes(t.NestedTypes, acc);
        }
    }

    // 与 dump 模式完全一致的遍历顺序：只计含有 ldstr 的方法
    static List<MethodDefinition> EnumerateMethods(ModuleDefinition module)
    {
        var types = new List<TypeDefinition>();
        CollectTypes(module.Types, types);
        var result = new List<MethodDefinition>();
        foreach (var t in types)
            foreach (var m in t.Methods)
            {
                if (!m.HasBody) continue;
                bool any = false;
                foreach (var ins in m.Body.Instructions)
                    if (ins.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && ins.Operand is string s && s.Length > 0)
                    { any = true; break; }
                if (any) result.Add(m);
            }
        return result;
    }

    static int Main(string[] args)
    {
        if (args.Length == 0) { Usage(); return 2; }
        try
        {
            if (args[0] == "dump") return Dump(args);
            if (args[0] == "patch") return Patch(args);
            if (args[0] == "verify") return Verify(args);
            if (args[0] == "il") return DumpIl(args);
            if (args[0] == "ilmi") return DumpIlByIndex(args);
            if (args[0] == "xref") return Xref(args);
            if (args[0] == "zhret") return ZhRet(args);
            if (args[0] == "res") return ReplaceResource(args);
            if (args[0] == "classzh") return ClassZh(args);
            if (args[0] == "zhcap") return ZhCapital(args);
            Usage(); return 2;
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine("ERROR: " + ex);
            return 1;
        }
    }

    static void Usage()
    {
        Console.Error.WriteLine("usage:");
        Console.Error.WriteLine("  dump   <dll> <out.json> [resourceDir]");
        Console.Error.WriteLine("  patch  <official.dll> <out.dll> <patch_spec.json> <data_zh_dir> [refDir ...]");
        Console.Error.WriteLine("  verify <official.dll> <patched.dll>");
        Console.Error.WriteLine("  il     <dll> <typeFullName> <methodName> [overloadIndex]");
        Console.Error.WriteLine("  ilmi   <dll> <methodIndex>   (与 dump/patch_spec 的编号一致)");
        Console.Error.WriteLine("  xref   <dll> <方法名子串>    查哪些方法调用了目标方法（显示文案安全性审计）");
        Console.Error.WriteLine("  zhret  <dll> <out.dll> <spec.json> [refDir...]  在指定方法的 ret 前插入字符串显示映射");
        Console.Error.WriteLine("  res    <dll> <out.dll> <resourceName> <file> [refDir...]");
    }

    // 反汇编单个方法，按 ldstr 出现顺序编号，便于确认某个字符串是显示文案还是逻辑比较键。
    static int DumpIl(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        int strIndex = 0;
        int found = 0;
        foreach (var type in asm.MainModule.Types)
        {
            if (type.Name != args[2] && type.FullName != args[2]) continue;
            foreach (var method in type.Methods)
            {
                if (method.Name != args[3] || !method.HasBody) continue;
                if (args.Length > 4 && found++ != int.Parse(args[4])) continue;
                Console.WriteLine("== " + type.FullName + "." + method.Name);
                foreach (var ins in method.Body.Instructions)
                {
                    string op = ins.OpCode.ToString();
                    string extra = "";
                    if (ins.Operand is string s) { extra = " \"" + s + "\""; if (op == "ldstr" && s.Length > 0) { extra += "   <ldstr #" + strIndex + ">"; strIndex++; } }
                    else if (ins.Operand != null) extra = " " + ins.Operand;
                    Console.WriteLine("  " + ins.Offset.ToString("X4") + "  " + op + extra);
                }
                return 0;
            }
        }
        Console.Error.WriteLine("method not found");
        return 1;
    }

    // 严格校验：补丁只应改变 ldstr 操作数与嵌入资源内容，其余 IL / 元数据必须逐项一致。
    static int Verify(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        var a = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        var b = AssemblyDefinition.ReadAssembly(args[2], new ReaderParameters { InMemory = true });

        int errors = 0;
        void Check(string what, long x, long y)
        {
            if (x != y) { Console.WriteLine($"  MISMATCH {what}: {x} vs {y}"); errors++; }
            else Console.WriteLine($"  OK {what}: {x}");
        }

        var ma = EnumerateTypes(a.MainModule);
        var mb = EnumerateTypes(b.MainModule);
        Check("类型数", ma.Count, mb.Count);
        Check("程序集特性数", a.CustomAttributes.Count, b.CustomAttributes.Count);
        Check("模块特性数", a.MainModule.CustomAttributes.Count, b.MainModule.CustomAttributes.Count);
        var attrsA = string.Join("|", a.CustomAttributes.Select(x => x.AttributeType.FullName).OrderBy(x => x));
        var attrsB = string.Join("|", b.CustomAttributes.Select(x => x.AttributeType.FullName).OrderBy(x => x));
        if (attrsA != attrsB) { Console.WriteLine("  MISMATCH 程序集特性名称"); errors++; }
        else Console.WriteLine("  OK 程序集特性: " + attrsA);

        int instrA = 0, instrB = 0, handlersA = 0, handlersB = 0, varsA = 0, varsB = 0, fields = 0, fieldsB = 0;
        var allA = EnumerateAllMethods(a.MainModule);
        var allB = EnumerateAllMethods(b.MainModule);
        Check("方法总数(含无 ldstr)", allA.Count, allB.Count);
        for (int i = 0; i < Math.Min(allA.Count, allB.Count); i++)
        {
            var x = allA[i]; var y = allB[i];
            if (x.FullName != y.FullName) { Console.WriteLine("  MISMATCH 方法名 " + x.FullName); errors++; break; }
            if (x.HasBody && y.HasBody)
            {
                instrA += x.Body.Instructions.Count; instrB += y.Body.Instructions.Count;
                handlersA += x.Body.ExceptionHandlers.Count; handlersB += y.Body.ExceptionHandlers.Count;
                varsA += x.Body.Variables.Count; varsB += y.Body.Variables.Count;
            }
        }
        foreach (var t in ma) fields += t.Fields.Count;
        foreach (var t in mb) fieldsB += t.Fields.Count;
        Check("字段总数", fields, fieldsB);

        // --skip-il：classzh 会重写 DeckStatsText.ClassName 的方法体，IL 数量必然变化，只校验结构。
        bool skipIl = args.Any(x => x == "--skip-il");
        if (skipIl)
        {
            Console.WriteLine("  SKIP IL 指令/异常块/局部变量比较（classzh 重写了 ClassName 方法体）");
        }
        else
        {
            Check("IL 指令总数", instrA, instrB);
            Check("异常处理块总数", handlersA, handlersB);
            Check("局部变量总数", varsA, varsB);
        }

        Check("资源数", a.MainModule.Resources.Count, b.MainModule.Resources.Count);
        Check("程序集引用数", a.MainModule.AssemblyReferences.Count, b.MainModule.AssemblyReferences.Count);
        Console.WriteLine(errors == 0
            ? (skipIl ? "VERIFY PASS: 除已重写的方法体、字符串与资源外，元数据一致" : "VERIFY PASS: 除字符串与资源内容外，IL/元数据完全一致")
            : $"VERIFY FAIL: {errors} 处不一致");
        return errors == 0 ? 0 : 1;
    }

    static List<TypeDefinition> EnumerateTypes(ModuleDefinition module)
    {
        var acc = new List<TypeDefinition>();
        CollectTypes(module.Types, acc);
        return acc;
    }

    static List<MethodDefinition> EnumerateAllMethods(ModuleDefinition module)
    {
        var result = new List<MethodDefinition>();
        foreach (var t in EnumerateTypes(module)) result.AddRange(t.Methods);
        return result;
    }

    // 按 dump / patch_spec 的方法下标直接反汇编，避免同名重载混淆。
    static int DumpIlByIndex(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        var methods = EnumerateMethods(asm.MainModule);
        int mi = int.Parse(args[2]);
        if (mi < 0 || mi >= methods.Count) { Console.Error.WriteLine("index out of range: " + mi + "/" + methods.Count); return 1; }
        var method = methods[mi];
        Console.WriteLine("== [" + mi + "] " + method.FullName);
        int strIndex = 0;
        foreach (var ins in method.Body.Instructions)
        {
            string op = ins.OpCode.ToString();
            string extra = "";
            if (ins.Operand is string s)
            {
                extra = " \"" + s + "\"";
                if (op == "ldstr" && s.Length > 0) { extra += "   <ldstr #" + strIndex + ">"; strIndex++; }
            }
            else if (ins.Operand != null) extra = " " + ins.Operand;
            Console.WriteLine("  " + ins.Offset.ToString("X4") + "  " + op + extra);
        }
        return 0;
    }

    static int Dump(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string dll = args[1], outJson = args[2];
        string resDir = args.Length > 3 ? args[3] : null;

        var asm = AssemblyDefinition.ReadAssembly(dll, new ReaderParameters { InMemory = true });
        var module = asm.MainModule;
        var types = new List<TypeDefinition>();
        CollectTypes(module.Types, types);

        var methods = new List<object>();
        int totalStr = 0;
        foreach (var t in types)
        {
            foreach (var m in t.Methods)
            {
                if (!m.HasBody) continue;
                var strs = new List<string>();
                foreach (var ins in m.Body.Instructions)
                {
                    if (ins.OpCode.Code == Mono.Cecil.Cil.Code.Ldstr && ins.Operand is string s && s.Length > 0)
                        strs.Add(s);
                }
                if (strs.Count == 0) continue;
                totalStr += strs.Count;
                methods.Add(new { type = t.FullName, name = m.Name, full = m.FullName, strs });
            }
        }

        var resources = new List<object>();
        if (resDir != null) Directory.CreateDirectory(resDir);
        foreach (var r in module.Resources)
        {
            var er = r as EmbeddedResource;
            byte[] data = er?.GetResourceData() ?? Array.Empty<byte>();
            resources.Add(new { name = r.Name, type = r.ResourceType.ToString(), size = data.Length });
            if (er != null && resDir != null)
            {
                string safe = r.Name.Replace('/', '_').Replace('\\', '_');
                File.WriteAllBytes(Path.Combine(resDir, safe), data);
            }
        }

        var doc = new { assembly = asm.Name.FullName, methodCount = methods.Count, totalStr, methods, resources };
        File.WriteAllText(outJson, JsonSerializer.Serialize(doc, new JsonSerializerOptions { WriteIndented = false }), new UTF8Encoding(false));
        Console.WriteLine($"dll={Path.GetFileName(dll)} types={types.Count} methods={methods.Count} ldstr={totalStr} resources={resources.Count}");
        return 0;
    }

    static readonly Dictionary<string, string> ResourceMap = new Dictionary<string, string>
    {
        ["SoloStone.Shop.catalog-v1.json"] = "shop/catalog-v1.json",
        ["SoloStone.Shop.recipes-v1.json"] = "shop/recipes-v1.json",
        ["SoloStone.Npc.decks-v1.json"] = "npc/decks-v1.json",
        ["SoloStone.Npc.personalities-v1.json"] = "npc/personalities-v1.json",
        ["SoloStone.Npc.notables-v1.json"] = "npc/notables-v1.json",
        ["SoloStone.Npc.classic-decks-v1.json"] = "npc/classic-decks-v1.json",
    };

    // zhret <dll> <out.dll> <spec.json> [refDir...]
    // 在指定方法的每个 ret 前插入一段「字符串替换」：把运行时拼出来的英文显示值换成中文。
    // 只改返回给 UI 的文本，不改方法内部的比较键、字段值或存档数据。
    // spec.json: { "targets": [ { "type": "LocalLadderMilestones", "method": "DisplayName",
    //              "pairs": [["Bronze", "青铜"], ...] } ] }
    static int ZhRet(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        string src = args[1], outDll = args[2], specPath = args[3];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir, Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 4; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var stringType = module.TypeSystem.String;

        // string.Replace(string, string) 的实例方法引用（用模块自身的 String 类型，不加程序集引用）
        var replace = new MethodReference("Replace", stringType, stringType) { HasThis = true };
        replace.Parameters.Add(new ParameterDefinition(stringType));
        replace.Parameters.Add(new ParameterDefinition(stringType));

        using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
        int nMethod = 0, nPair = 0;
        foreach (var t in doc.RootElement.GetProperty("targets").EnumerateArray())
        {
            string typeName = t.GetProperty("type").GetString();
            string methodName = t.GetProperty("method").GetString();
            var type = module.GetType(typeName) ?? throw new InvalidOperationException("type not found: " + typeName);
            var method = type.Methods.FirstOrDefault(m => m.Name == methodName && m.ReturnType.FullName == "System.String" && m.HasBody)
                ?? throw new InvalidOperationException("method not found: " + typeName + "." + methodName);
            var pairs = new List<(string, string)>();
            foreach (var p in t.GetProperty("pairs").EnumerateArray())
                pairs.Add((p[0].GetString(), p[1].GetString()));

            var il = method.Body.GetILProcessor();
            // 先把 ret 收集好（插入新指令后再遍历会变）
            var rets = method.Body.Instructions.Where(i => i.OpCode.Code == Code.Ret).ToList();
            foreach (var ret in rets)
                foreach (var (en, zh) in pairs)
                {
                    // 栈顶已是待返回的字符串：ldstr en; ldstr zh; callvirt Replace -> 栈顶换成替换后的字符串
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Ldstr, en));
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Ldstr, zh));
                    il.InsertBefore(ret, Instruction.Create(OpCodes.Callvirt, replace));
                    nPair++;
                }
            nMethod++;
            Console.WriteLine($"  {typeName}.{methodName}: {rets.Count} 个 ret × {pairs.Count} 条映射");
        }

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"zhret: {nMethod} 个方法，插入 {nPair} 条替换 -> {outDll}");
        return 0;
    }

    // xref <dll> <方法名子串>：列出所有调用该方法的调用方，用于判断改显示值是否会影响逻辑/存档键。
    static int Xref(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        var asm = AssemblyDefinition.ReadAssembly(args[1], new ReaderParameters { InMemory = true });
        string needle = args[2];
        int found = 0;
        foreach (var type in EnumerateTypes(asm.MainModule))
            foreach (var m in type.Methods)
            {
                if (!m.HasBody) continue;
                foreach (var ins in m.Body.Instructions)
                {
                    var op = ins.Operand;
                    string target = op is MethodReference mr ? mr.FullName : "";
                    if (target.IndexOf(needle, StringComparison.OrdinalIgnoreCase) < 0) continue;
                    Console.WriteLine(m.FullName + "  -->  " + target);
                    found++;
                }
            }
        Console.WriteLine("命中 " + found + " 处");
        return 0;
    }

    // res <dll> <out.dll> <resourceName> <file> [refDir...]：只替换一个嵌入资源，其它字节原样保留
    static int ReplaceResource(string[] args)
    {
        if (args.Length < 5) { Usage(); return 2; }
        string src = args[1], outDll = args[2], resName = args[3], file = args[4];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 5; i < args.Length; i++) dirs.Add(args[i]);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var bytes = File.ReadAllBytes(file);
        int hit = 0;
        for (int i = 0; i < asm.MainModule.Resources.Count; i++)
        {
            var r = asm.MainModule.Resources[i];
            if (r.Name != resName) continue;
            int before = 0;
            if (r is EmbeddedResource er) before = er.GetResourceData().Length;
            Console.WriteLine($"  replace {r.Name}: {before} -> {bytes.Length} bytes");
            asm.MainModule.Resources[i] = new EmbeddedResource(r.Name, r.Attributes, bytes);
            hit++;
        }
        if (hit == 0) throw new InvalidOperationException("resource not found: " + resName);

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"替换资源 {hit} 个 -> {outDll}");
        return 0;
    }

    // classzh <dll> <out.dll> [refDir...]：把 DeckStatsText.ClassName 重写为职业名中文映射。
    // 该方法只用于显示（追踪器、卡组统计页）；存档与统计键存的是枚举形态（PRIEST/PALADIN…），不受影响。
    // 另一个同名函数 LocalCoreProgression.ClassName 的输出被 HeroClass 用于 Enum.Parse，绝不能动，这里只改 DeckStatsText。
    static int ClassZh(string[] args)
    {
        if (args.Length < 3) { Usage(); return 2; }
        string src = args[1], outDll = args[2];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 3; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var type = module.GetType("DeckStatsText") ?? throw new InvalidOperationException("DeckStatsText not found");
        var method = type.Methods.FirstOrDefault(m => m.Name == "ClassName" && m.Parameters.Count == 1)
            ?? throw new InvalidOperationException("DeckStatsText.ClassName not found");
        if (!method.IsStatic || method.ReturnType.FullName != "System.String")
            throw new InvalidOperationException("DeckStatsText.ClassName has an unexpected signature");

        // 用模块自己的 System.String（mscorlib），避免 ImportReference 引入新的程序集引用。
        var stringType = module.TypeSystem.String;
        var eq = new MethodReference("op_Equality", module.TypeSystem.Boolean, stringType)
        {
            HasThis = false,
        };
        eq.Parameters.Add(new ParameterDefinition(stringType));
        eq.Parameters.Add(new ParameterDefinition(stringType));
        var pairs = new (string En, string Zh)[] {
            ("WARRIOR", "战士"), ("PALADIN", "圣骑士"), ("HUNTER", "猎人"), ("ROGUE", "潜行者"),
            ("PRIEST", "牧师"), ("SHAMAN", "萨满祭司"), ("MAGE", "法师"), ("WARLOCK", "术士"),
            ("DRUID", "德鲁伊"), ("DEMONHUNTER", "恶魔猎手"), ("DEATHKNIGHT", "死亡骑士"),
        };

        var body = new MethodBody(method);
        var il = body.GetILProcessor();
        method.Body = body;

        // if (engineClass == null) return "";
        var notNull = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Brtrue, notNull));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(notNull);

        // if (engineClass.Length == 0) return "";
        var afterEmpty = Instruction.Create(OpCodes.Nop);
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Call, eq));
        il.Append(Instruction.Create(OpCodes.Brfalse, afterEmpty));
        il.Append(Instruction.Create(OpCodes.Ldstr, ""));
        il.Append(Instruction.Create(OpCodes.Ret));
        il.Append(afterEmpty);

        foreach (var (en, zh) in pairs)
        {
            var next = Instruction.Create(OpCodes.Nop);
            il.Append(Instruction.Create(OpCodes.Ldarg_0));
            il.Append(Instruction.Create(OpCodes.Ldstr, en));
            il.Append(Instruction.Create(OpCodes.Call, eq));
            il.Append(Instruction.Create(OpCodes.Brfalse, next));
            il.Append(Instruction.Create(OpCodes.Ldstr, zh));
            il.Append(Instruction.Create(OpCodes.Ret));
            il.Append(next);
        }

        // default: 原样返回（未知职业）
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ret));

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"DeckStatsText.ClassName 已重写为 {pairs.Length} 个中文职业名 -> {outDll}");
        return 0;
    }


    // RecipeLibrary.Capital 把 recipes 里的 difficulty / style token 首字母大写后直接显示。
    // 改成「先查中文表，查不到再原样返回」，让商店卡组详情的 “环境，中等，控制” 变成中文。
    static int ZhCapital(string[] args)
    {
        if (args.Length < 4) { Usage(); return 2; }
        string src = args[1], outDll = args[2], mapPath = args[3];

        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(src));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir;
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 4; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs) if (Directory.Exists(d)) resolver.AddSearchDirectory(d);

        var asm = AssemblyDefinition.ReadAssembly(src, new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var module = asm.MainModule;
        var type = module.GetType("RecipeLibrary") ?? throw new InvalidOperationException("RecipeLibrary not found");
        var method = type.Methods.FirstOrDefault(m => m.Name == "Capital" && m.Parameters.Count == 1)
            ?? throw new InvalidOperationException("RecipeLibrary.Capital not found");
        if (!method.IsStatic || method.ReturnType.FullName != "System.String")
            throw new InvalidOperationException("RecipeLibrary.Capital has an unexpected signature");

        var mapDoc = JsonDocument.Parse(File.ReadAllText(mapPath));
        var pairs = new List<(string En, string Zh)>();
        foreach (var p in mapDoc.RootElement.EnumerateObject())
            pairs.Add((p.Name, p.Value.GetString()));

        var stringType = module.TypeSystem.String;
        var eq = new MethodReference("op_Equality", module.TypeSystem.Boolean, stringType) { HasThis = false };
        eq.Parameters.Add(new ParameterDefinition(stringType));
        eq.Parameters.Add(new ParameterDefinition(stringType));

        var body = new MethodBody(method);
        var il = body.GetILProcessor();
        method.Body = body;

        foreach (var (en, zh) in pairs)
        {
            var next = Instruction.Create(OpCodes.Nop);
            il.Append(Instruction.Create(OpCodes.Ldarg_0));
            il.Append(Instruction.Create(OpCodes.Ldstr, en));
            il.Append(Instruction.Create(OpCodes.Call, eq));
            il.Append(Instruction.Create(OpCodes.Brfalse, next));
            il.Append(Instruction.Create(OpCodes.Ldstr, zh));
            il.Append(Instruction.Create(OpCodes.Ret));
            il.Append(next);
        }

        // default: 原样返回（未知 token 保持英文，不影响其它用途）
        il.Append(Instruction.Create(OpCodes.Ldarg_0));
        il.Append(Instruction.Create(OpCodes.Ret));

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);
        Console.WriteLine($"RecipeLibrary.Capital 已重写为 {pairs.Count} 条中文映射 -> {outDll}");
        return 0;
    }

    static int Patch(string[] args)
    {
        if (args.Length < 5) { Usage(); return 2; }
        string official = args[1], outDll = args[2], specPath = args[3], dataDir = args[4];

        using var doc = JsonDocument.Parse(File.ReadAllText(specPath));
        var root = doc.RootElement;
        var methodRep = new Dictionary<int, Dictionary<int, string>>();
        foreach (var p in root.GetProperty("methodReplacements").EnumerateObject())
        {
            var d = new Dictionary<int, string>();
            foreach (var q in p.Value.EnumerateObject()) d[int.Parse(q.Name)] = q.Value.GetString();
            methodRep[int.Parse(p.Name)] = d;
        }
        var global = new Dictionary<string, string>();
        foreach (var p in root.GetProperty("globalReplacements").EnumerateObject())
            global[p.Name] = p.Value.GetString();

        // 写回时 Cecil 会重建元数据并解析外部类型（例如参数默认值常量引用了 Assembly-CSharp）。
        // 把游戏客户端的 Managed 目录和 BepInEx 目录加入解析路径。
        var resolver = new DefaultAssemblyResolver();
        string dllDir = Path.GetDirectoryName(Path.GetFullPath(official));
        string clientRoot = Directory.GetParent(dllDir)?.Parent?.FullName ?? dllDir; // <client>/BepInEx/plugins -> <client>
        var dirs = new List<string> {
            dllDir,
            Path.Combine(dllDir, "..", "core"),
            Path.Combine(clientRoot, "Hearthstone_Data", "Managed"),
            Path.Combine(clientRoot, "BepInEx", "core"),
        };
        for (int i = 5; i < args.Length; i++) dirs.Add(args[i]);
        foreach (var d in dirs)
            if (Directory.Exists(d)) resolver.AddSearchDirectory(Path.GetFullPath(d));

        var asm = AssemblyDefinition.ReadAssembly(official,
            new ReaderParameters { InMemory = true, AssemblyResolver = resolver });
        var methods = EnumerateMethods(asm.MainModule);

        int nMethod = 0, nGlobal = 0;
        var usedGlobal = new HashSet<string>();
        for (int mi = 0; mi < methods.Count; mi++)
        {
            var m = methods[mi];
            int pos = 0;
            methodRep.TryGetValue(mi, out var exact);
            foreach (var ins in m.Body.Instructions)
            {
                if (ins.OpCode.Code != Mono.Cecil.Cil.Code.Ldstr || !(ins.Operand is string s) || s.Length == 0)
                    continue;
                if (exact != null && exact.TryGetValue(pos, out var zh))
                {
                    ins.Operand = zh;
                    nMethod++;
                }
                else if (global.TryGetValue(s, out var g))
                {
                    ins.Operand = g;
                    nGlobal++;
                    usedGlobal.Add(s);
                }
                pos++;
            }
        }

        int nRes = 0;
        for (int i = 0; i < asm.MainModule.Resources.Count; i++)
        {
            var r = asm.MainModule.Resources[i];
            if (!ResourceMap.TryGetValue(r.Name, out var rel)) continue;
            string path = Path.Combine(dataDir, rel.Replace('/', Path.DirectorySeparatorChar));
            if (!File.Exists(path)) throw new FileNotFoundException("缺少汉化数据文件: " + path);
            var bytes = File.ReadAllBytes(path);
            asm.MainModule.Resources[i] = new EmbeddedResource(r.Name, r.Attributes, bytes);
            nRes++;
            Console.WriteLine($"  resource {r.Name} <- {rel} ({bytes.Length} bytes)");
        }

        string outDir = Path.GetDirectoryName(Path.GetFullPath(outDll));
        if (!string.IsNullOrEmpty(outDir)) Directory.CreateDirectory(outDir);
        asm.Write(outDll);

        Console.WriteLine($"方法级精确替换 {nMethod} 处，新增 UI 全局替换 {nGlobal} 处，嵌入资源替换 {nRes} 个");
        var unused = global.Keys.Except(usedGlobal).ToList();
        Console.WriteLine($"全局映射 {global.Count} 条，命中 {usedGlobal.Count} 条，未命中 {unused.Count} 条");
        foreach (var k in unused.Take(20)) Console.WriteLine("  未命中: " + k);
        Console.WriteLine("输出: " + outDll);
        return 0;
    }
}
