"""vkcore.py: Vulkan with ray queries, taken from the film of the three shells (hollow/vkrt.py), without its scene"""
import os, re, subprocess, hashlib, time, numpy as np, cffi
HERE = os.path.dirname(os.path.abspath(__file__)); ffi = cffi.FFI()
from collections import deque
_ring, _new = deque(maxlen=60000), ffi.new                                     # what a struct only points to must stay alive until the call is over
def _held(*a, **k): x = _new(*a, **k); _ring.append(x); return x
ffi.new = _held
ffi.cdef(open(f'{HERE}/vk/vk.h').read()); L = ffi.dlopen('vulkan-1.dll'); NOL = 2147483647
GLSLANG = os.environ.get('GLSLANG', 'glslangValidator')
def ck(r):
    if r != 0: raise RuntimeError(f'Vulkan result {r}')
OPAQUE = (0., 3., 4.)                                                          # kinds that every ray meets; the others are asked for one by one
WALKS = """
layout(binding=17) uniform accelerationStructureEXT world;
bool want(float k, int mode){ return mode == 0 ? true : (k == 0. || k == 3. || k == 4. || k == 9.); }
int trib(int id, bool mv, int geo, int prim){ ivec4 k = mv ? mi[id].k : si[id].k; return k.x + (geo == 1 ? k.y : 0) + prim; }
void near_all(inout Hit h, vec3 o, vec3 d, int mode){ rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsNoneEXT, mode == 1 ? 4u : mode == 2 ? 20u : 1u, o, 1e-4, d, h.t);
  while (rayQueryProceedEXT(q)) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, false); int t = trib(cu & 0x7fffff, (cu & 0x800000) != 0, rayQueryGetIntersectionGeometryIndexEXT(q, false), rayQueryGetIntersectionPrimitiveIndexEXT(q, false)); if (want(tr[t].v0.w, mode)) rayQueryConfirmIntersectionEXT(q); }
  if (rayQueryGetIntersectionTypeEXT(q, true) == gl_RayQueryCommittedIntersectionTriangleEXT) { int cu = rayQueryGetIntersectionInstanceCustomIndexEXT(q, true); h.t = rayQueryGetIntersectionTEXT(q, true); h.uv = rayQueryGetIntersectionBarycentricsEXT(q, true); h.inst = cu & 0x7fffff; h.mv = (cu & 0x800000) != 0; h.sh = int(rayQueryGetIntersectionInstanceShaderBindingTableRecordOffsetEXT(q, true)); h.tri = trib(h.inst, h.mv, rayQueryGetIntersectionGeometryIndexEXT(q, true), rayQueryGetIntersectionPrimitiveIndexEXT(q, true)); } }
bool any_hit(vec3 o, vec3 d, float tm, uint mask){ if (tm <= 1e-4) return false; rayQueryEXT q; rayQueryInitializeEXT(q, world, gl_RayFlagsTerminateOnFirstHitEXT | gl_RayFlagsCullNoOpaqueEXT, mask, o, 1e-4, d, tm); while (rayQueryProceedEXT(q)) {} return rayQueryGetIntersectionTypeEXT(q, true) != gl_RayQueryCommittedIntersectionNoneEXT; }
"""
SZ = dict(float=1, int=1, vec2=2, vec3=3, vec4=4, ivec2=2, ivec3=3, ivec4=4, mat3=12)
def convert(common, body, pictures):
    """-> Vulkan text, table name -> (slot, type, count)"""
    a, b = common.index('// mode 0 picture'), common.index('vec3 oct('); t = common[:a] + WALKS + common[b:] + body; tab = {}; n = 0; arr = {}; load = []
    t = re.sub(r'#version 430|#pragma[^\n]*', '', t); 
    def un(m):
        nonlocal n
        ty, rest = m.group(1), m.group(2)
        if ty == 'sampler2DArray': return '\n'.join(f'layout(binding={30 + ["texc", "texn", "texa"].index(v.strip())}) uniform sampler2DArray {v.strip()};' for v in rest.split(','))
        o = []
        for v in rest.split(','):
            q = re.match(r'\s*(\w+)\s*(?:\[(\d+)\])?', v); nm, c = q.group(1), int(q.group(2) or 0); tab[nm] = (n, ty, c)
            if c: arr[nm] = (n, ty)                                            # lists are read where they are needed
            else: sw = {1: 'x', 2: 'xy', 3: 'xyz', 4: 'xyzw'}[SZ[ty]]; o.append(f'{ty} {nm};'); load.append(f'{nm} = floatBitsToInt(U[PC_.x + {n}].{sw});' if ty[0] == 'i' else f'{nm} = U[PC_.x + {n}].{sw};')
            n += max(c, 1)
        return ' '.join(o)
    t = re.sub(r'(?<!\) )uniform (float|int|vec2|vec3|vec4|ivec2|ivec3|ivec4|mat3|sampler2DArray) ([^;]*);', un, t)
    for nm, (sl, ty) in arr.items():
        o, i = [], 0
        for m in re.finditer(rf'\b{nm}\[', t):
            if m.start() < i: raise RuntimeError('nested ' + nm)
            k, d = m.end(), 1
            while d: d += {'[': 1, ']': -1}.get(t[k], 0); k += 1
            r = f'U[PC_.x + {sl} + ({t[m.end():k - 1]})]'; o.append(t[i:m.start()] + (f'floatBitsToInt({r})' if ty[0] == 'i' else r)); i = k
        t = ''.join(o) + t[i:]
    t = re.sub(r'layout\(rgba32f, binding=(\d)\)(?: writeonly| readonly)? uniform(?: writeonly| readonly)? image2D (\w+);', lambda m: f'layout(std430, binding={20 + int(m.group(1))}) buffer I{m.group(1)}_ {{ vec4 {m.group(2)}[]; }};', t)
    t = re.sub(r'void main\(\)\s*\{', 'void main_(){ ', t); t = '#version 460\n#extension GL_EXT_ray_query : require\n#define imageLoad(I, P) I[(P).y*res.x + (P).x]\n#define imageStore(I, P, V) I[(P).y*res.x + (P).x] = V\nlayout(std430, binding=18) readonly buffer BU { vec4 U[]; };\nlayout(push_constant) uniform P_ { ivec4 PC_; };\n' + t + '\nvoid main(){ ' + ' '.join(load) + ' main_(); }\n'
    return t, tab, n
def spirv(text, name):
    os.makedirs(f'{HERE}/vk/spv', exist_ok=True); h = hashlib.sha1(text.encode()).hexdigest()[:16]; f = f'{HERE}/vk/spv/{name}_{h}'
    if not os.path.exists(f + '.spv'):
        open(f + '.comp', 'w', encoding='utf-8').write(text); r = subprocess.run([GLSLANG, '-V', '--target-env', 'vulkan1.2', '-o', f + '.tmp', f + '.comp'], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stdout[:3000])
        os.replace(f + '.tmp', f + '.spv')
    return open(f + '.spv', 'rb').read()
class Buf: pass
class VK:
    def __init__(s):
        app = ffi.new('VkApplicationInfo*', dict(sType=0, apiVersion=(1 << 22) | (2 << 12))); ci = ffi.new('VkInstanceCreateInfo*', dict(sType=1, pApplicationInfo=app)); p = ffi.new('VkInstance*'); ck(L.vkCreateInstance(ci, ffi.NULL, p)); s.inst = p[0]; n = ffi.new('uint32_t*'); L.vkEnumeratePhysicalDevices(s.inst, n, ffi.NULL); ds = ffi.new('VkPhysicalDevice[]', n[0]); L.vkEnumeratePhysicalDevices(s.inst, n, ds); pr = ffi.new('VkPhysicalDeviceProperties*'); s.pd = None
        for d in ds:
            L.vkGetPhysicalDeviceProperties(d, pr)
            if pr.vendorID == 0x10de: s.pd = d; break
        s.mem = ffi.new('VkPhysicalDeviceMemoryProperties*'); L.vkGetPhysicalDeviceMemoryProperties(s.pd, s.mem); s.qf = 0; pri = ffi.new('float[]', [.5]); q = ffi.new('VkDeviceQueueCreateInfo*', dict(sType=2, queueFamilyIndex=s.qf, queueCount=1, pQueuePriorities=pri))
        rq = ffi.new('XRQFeatures*'); rq.sType = 1000348013; rq.rayQuery = 1; af = ffi.new('XASFeatures*'); af.sType = 1000150013; af.pNext = rq; af.f[0] = 1; f12 = ffi.new('VkPhysicalDeviceVulkan12Features*'); f12.sType = 51; f12.pNext = af; f12.bufferDeviceAddress = 1; f12.descriptorIndexing = 1; f2 = ffi.new('VkPhysicalDeviceFeatures*'); f2.shaderInt64 = 0
        ex = [ffi.new('char[]', x) for x in (b'VK_KHR_acceleration_structure', b'VK_KHR_ray_query', b'VK_KHR_deferred_host_operations')]; ea = ffi.new('char*[]', ex); dc = ffi.new('VkDeviceCreateInfo*', dict(sType=3, pNext=f12, queueCreateInfoCount=1, pQueueCreateInfos=q, enabledExtensionCount=len(ex), ppEnabledExtensionNames=ea, pEnabledFeatures=f2)); p = ffi.new('VkDevice*'); ck(L.vkCreateDevice(s.pd, dc, ffi.NULL, p)); s.d = p[0]; p = ffi.new('VkQueue*'); L.vkGetDeviceQueue(s.d, s.qf, 0, p); s.q = p[0]
        g = lambda n, t: ffi.cast(t, L.vkGetDeviceProcAddr(s.d, n)); s.fCreate = g(b'vkCreateAccelerationStructureKHR', 'XfnCreate'); s.fSizes = g(b'vkGetAccelerationStructureBuildSizesKHR', 'XfnSizes'); s.fBuild = g(b'vkCmdBuildAccelerationStructuresKHR', 'XfnBuild'); s.fAddr = g(b'vkGetAccelerationStructureDeviceAddressKHR', 'XfnAddr')
        p = ffi.new('VkCommandPool*'); ck(L.vkCreateCommandPool(s.d, ffi.new('VkCommandPoolCreateInfo*', dict(sType=39, flags=2, queueFamilyIndex=s.qf)), ffi.NULL, p)); s.pool = p[0]; s.pc = ffi.new('VkCommandBuffer*'); ck(L.vkAllocateCommandBuffers(s.d, ffi.new('VkCommandBufferAllocateInfo*', dict(sType=40, commandPool=s.pool, level=0, commandBufferCount=1)), s.pc)); s.cb = s.pc[0]; s.pf = ffi.new('VkFence*'); ck(L.vkCreateFence(s.d, ffi.new('VkFenceCreateInfo*', dict(sType=8)), ffi.NULL, s.pf)); s.keep = []
        s.bi = ffi.new('VkCommandBufferBeginInfo*', dict(sType=42, flags=1)); s.si = ffi.new('VkSubmitInfo*', dict(sType=4, commandBufferCount=1, pCommandBuffers=s.pc)); s.mb = ffi.new('VkMemoryBarrier*', dict(sType=46, srcAccessMask=0x18000 | 0x60 | 0x600000, dstAccessMask=0x18000 | 0x60 | 0x600000))
    def begin(s): ck(L.vkBeginCommandBuffer(s.cb, s.bi)); return s.cb
    def barrier(s): L.vkCmdPipelineBarrier(s.cb, 0x10000, 0x10000, 0, 1, s.mb, 0, ffi.NULL, 0, ffi.NULL)
    def end(s): ck(L.vkEndCommandBuffer(s.cb)); ck(L.vkQueueSubmit(s.q, 1, s.si, s.pf[0])); r = L.vkWaitForFences(s.d, 1, s.pf, 1, 30 * 10 ** 9); ck(r); L.vkResetFences(s.d, 1, s.pf)
    def buffer(s, size, data=None, host=False, usage=0):
        """device local; host: mapped and cached"""
        size = max(int(size), 64); b = Buf(); b.size = size; u = 0x20 | 1 | 2 | 0x20000 | 0x80000 | usage; p = ffi.new('VkBuffer*'); ck(L.vkCreateBuffer(s.d, ffi.new('VkBufferCreateInfo*', dict(sType=12, size=size, usage=u, sharingMode=0)), ffi.NULL, p)); b.b = p[0]; r = ffi.new('VkMemoryRequirements*'); L.vkGetBufferMemoryRequirements(s.d, b.b, r); fl = ffi.new('VkMemoryAllocateFlagsInfo*', dict(sType=1000060000, flags=2)); p = ffi.new('VkDeviceMemory*'); ck(L.vkAllocateMemory(s.d, ffi.new('VkMemoryAllocateInfo*', dict(sType=5, pNext=fl, allocationSize=r.size, memoryTypeIndex=s.mtype(r.memoryTypeBits, 0xe if host else 1))), ffi.NULL, p)); b.m = p[0]; ck(L.vkBindBufferMemory(s.d, b.b, b.m, 0)); b.a = L.vkGetBufferDeviceAddress(s.d, ffi.new('VkBufferDeviceAddressInfo*', dict(sType=1000244001, buffer=b.b)))
        if host: pp = ffi.new('void**'); ck(L.vkMapMemory(s.d, b.m, 0, size, 0, pp)); b.np = np.frombuffer(ffi.buffer(pp[0], size), 'u1')
        if data is not None: s.write(b, data)
        return b
    def mtype(s, bits, want):
        for w in (want, want & ~8, 6 if want > 1 else 1):
            for i in range(s.mem.memoryTypeCount):
                if bits >> i & 1 and (s.mem.memoryTypes[i].propertyFlags & w) == w: return i
        raise RuntimeError('memory')
    def free(s, b): L.vkDestroyBuffer(s.d, b.b, ffi.NULL); L.vkFreeMemory(s.d, b.m, ffi.NULL)
    def write(s, b, data, at=0):
        a = np.ascontiguousarray(data).view('u1').ravel() if isinstance(data, np.ndarray) else np.frombuffer(data, 'u1')
        if hasattr(b, 'np'): b.np[at:at + len(a)] = a; return
        t = s.buffer(len(a), host=True); t.np[:len(a)] = a; s.begin(); L.vkCmdCopyBuffer(s.cb, t.b, b.b, 1, ffi.new('VkBufferCopy*', (0, at, len(a)))); s.end(); s.free(t)
    def read(s, b, at=0, size=None):
        size = size or b.size; t = s.buffer(size, host=True); s.begin(); s.barrier(); L.vkCmdCopyBuffer(s.cb, b.b, t.b, 1, ffi.new('VkBufferCopy*', (at, 0, size))); s.end(); o = t.np.copy(); s.free(t); return o
    def texture(s, A, repeat):
        """layers of rgba bytes -> picture array with all its sizes"""
        lv = [np.ascontiguousarray(A)]; n, h, w, _ = A.shape
        while lv[-1].shape[1] > 1 and lv[-1].shape[2] > 1: x = lv[-1].astype('u2'); lv.append(((x[:, ::2, ::2] + x[:, 1::2, ::2] + x[:, ::2, 1::2] + x[:, 1::2, 1::2] + 2) >> 2).astype('u1'))
        p = ffi.new('VkImage*'); ic = ffi.new('VkImageCreateInfo*', dict(sType=14, imageType=1, format=37, mipLevels=len(lv), arrayLayers=n, samples=1, tiling=0, usage=2 | 4, sharingMode=0, initialLayout=0)); ic.extent.width, ic.extent.height, ic.extent.depth = w, h, 1; ck(L.vkCreateImage(s.d, ic, ffi.NULL, p)); im = p[0]; r = ffi.new('VkMemoryRequirements*'); L.vkGetImageMemoryRequirements(s.d, im, r); p = ffi.new('VkDeviceMemory*'); ck(L.vkAllocateMemory(s.d, ffi.new('VkMemoryAllocateInfo*', dict(sType=5, allocationSize=r.size, memoryTypeIndex=s.mtype(r.memoryTypeBits, 1))), ffi.NULL, p)); ck(L.vkBindImageMemory(s.d, im, p[0], 0))
        t = s.buffer(sum(x.nbytes for x in lv), host=True); cp = ffi.new('VkBufferImageCopy[]', len(lv)); o = 0
        for i, x in enumerate(lv): t.np[o:o + x.nbytes] = x.ravel(); c = cp[i]; c.bufferOffset = o; c.imageSubresource.aspectMask = 1; c.imageSubresource.mipLevel = i; c.imageSubresource.layerCount = n; c.imageExtent.width, c.imageExtent.height, c.imageExtent.depth = x.shape[2], x.shape[1], 1; o += x.nbytes
        def lay(a, b, sa, da): q = ffi.new('VkImageMemoryBarrier*', dict(sType=45, srcAccessMask=sa, dstAccessMask=da, oldLayout=a, newLayout=b, srcQueueFamilyIndex=0xffffffff, dstQueueFamilyIndex=0xffffffff, image=im)); q.subresourceRange.aspectMask = 1; q.subresourceRange.levelCount = len(lv); q.subresourceRange.layerCount = n; L.vkCmdPipelineBarrier(s.cb, 0x10000, 0x10000, 0, 0, ffi.NULL, 0, ffi.NULL, 1, q)
        s.begin(); lay(0, 7, 0, 0x1000); L.vkCmdCopyBufferToImage(s.cb, t.b, im, 7, len(lv), cp); lay(7, 5, 0x1000, 0x20); s.end(); s.free(t)
        vc = ffi.new('VkImageViewCreateInfo*', dict(sType=15, image=im, viewType=5, format=37)); vc.subresourceRange.aspectMask = 1; vc.subresourceRange.levelCount = len(lv); vc.subresourceRange.layerCount = n; p = ffi.new('VkImageView*'); ck(L.vkCreateImageView(s.d, vc, ffi.NULL, p)); v = p[0]; m = 0 if repeat else 2; p = ffi.new('VkSampler*'); ck(L.vkCreateSampler(s.d, ffi.new('VkSamplerCreateInfo*', dict(sType=31, magFilter=1, minFilter=1, mipmapMode=1, addressModeU=m, addressModeV=m, addressModeW=m, maxLod=16.)), ffi.NULL, p)); return p[0], v
    def tree(s, build, counts, ranges, old=None, rec=False):
        """acceleration structure from a filled XBuild. rec: only record it"""
        if old is None:
            sz = ffi.new('XSizes*'); sz.sType = 1000150020; s.fSizes(s.d, 1, build, counts, sz); o = Buf(); o.buf = s.buffer(sz.size, usage=0x100000); o.scr = s.buffer(sz.buildScratch + 256); c = ffi.new('XCreate*', dict(sType=1000150017, buffer=o.buf.b, size=sz.size, type=build.type)); p = ffi.new('XAS*'); ck(s.fCreate(s.d, c, ffi.NULL, p)); o.h = p; o.addr = s.fAddr(s.d, ffi.new('XAddrInfo*', dict(sType=1000150002, **{'as': p[0]})))
        else: o = old
        build.dst = o.h[0]; build.scratchData.deviceAddress = (o.scr.a + 255) & ~255; rp = ffi.new('XRange*[]', [ranges]); 
        if not rec: s.begin()
        s.fBuild(s.cb, 1, build, rp); s.barrier()
        if not rec: s.end(); s.free(o.scr) if build.type == 1 else None
        s.keep = [build, ranges, rp]; return o
    def program(s, text, tab, n, name, binds, tex, sets=1):
        """binds: binding -> 's' storage buffer | 'a' tree | 't' picture"""
        code = spirv(text, name); g = Buf(); g.tab = tab; g.U = np.zeros((max(n, 1), 4), 'f4'); g.ub = s.buffer(g.U.nbytes, host=True); g.binds = binds; T = dict(s=7, a=1000150000, t=1); lb = ffi.new('VkDescriptorSetLayoutBinding[]', len(binds))
        for i, (b, k) in enumerate(binds.items()): lb[i].binding = b; lb[i].descriptorType = ffi.cast('VkDescriptorType', T[k]); lb[i].descriptorCount = 1; lb[i].stageFlags = 0x20
        p = ffi.new('VkDescriptorSetLayout*'); ck(L.vkCreateDescriptorSetLayout(s.d, ffi.new('VkDescriptorSetLayoutCreateInfo*', dict(sType=32, bindingCount=len(binds), pBindings=lb)), ffi.NULL, p)); g.sl = p; pl = ffi.new('VkPipelineLayout*'); ck(L.vkCreatePipelineLayout(s.d, ffi.new('VkPipelineLayoutCreateInfo*', dict(sType=30, setLayoutCount=1, pSetLayouts=p, pushConstantRangeCount=1, pPushConstantRanges=ffi.new('VkPushConstantRange*', (0x20, 0, 16)))), ffi.NULL, pl)); g.pl = pl[0]
        cw = ffi.from_buffer('uint32_t[]', bytearray(code)); sm = ffi.new('VkShaderModule*'); ck(L.vkCreateShaderModule(s.d, ffi.new('VkShaderModuleCreateInfo*', dict(sType=16, codeSize=len(code), pCode=cw)), ffi.NULL, sm)); nm = ffi.new('char[]', b'main'); pc = ffi.new('VkComputePipelineCreateInfo*', dict(sType=29, layout=g.pl)); pc.stage.sType = 18; pc.stage.stage = 0x20; pc.stage.module = sm[0]; pc.stage.pName = nm; pp = ffi.new('VkPipeline*'); ck(L.vkCreateComputePipelines(s.d, ffi.NULL, 1, pc, ffi.NULL, pp)); g.p = pp[0]
        ps = ffi.new('VkDescriptorPoolSize[]', 3)
        for i, k in enumerate('sat'): ps[i].type = ffi.cast('VkDescriptorType', T[k]); ps[i].descriptorCount = 24 * sets
        dp = ffi.new('VkDescriptorPool*'); ck(L.vkCreateDescriptorPool(s.d, ffi.new('VkDescriptorPoolCreateInfo*', dict(sType=33, maxSets=sets, poolSizeCount=3, pPoolSizes=ps)), ffi.NULL, dp)); ds = ffi.new('VkDescriptorSet[]', sets); ck(L.vkAllocateDescriptorSets(s.d, ffi.new('VkDescriptorSetAllocateInfo*', dict(sType=34, descriptorPool=dp[0], descriptorSetCount=sets, pSetLayouts=ffi.new('VkDescriptorSetLayout[]', [p[0]] * sets))), ds)); g.ds = ds; g.dp = [ffi.new('VkDescriptorSet*', ds[i]) for i in range(sets)]; [s.bind(g, 18, g.ub, i) for i in range(sets)]
        for i, (sa, v) in enumerate(tex):
            if 30 + i in binds: [s.bind(g, 30 + i, (sa, v), j) for j in range(sets)]
        return g
    def bind(s, g, b, x, j=0):
        w = ffi.new('VkWriteDescriptorSet*', dict(sType=35, dstSet=g.ds[j], dstBinding=b, descriptorCount=1)); k = g.binds[b]
        if k == 's': i = ffi.new('VkDescriptorBufferInfo*', (x.b, 0, x.size)); w.descriptorType = 7; w.pBufferInfo = i
        elif k == 't': i = ffi.new('VkDescriptorImageInfo*'); i.sampler, i.imageView = x; i.imageLayout = 5; w.descriptorType = 1; w.pImageInfo = i
        else: i = ffi.new('XWrite*', dict(sType=1000150007, count=1, p=x.h)); w.descriptorType = ffi.cast('VkDescriptorType', 1000150000); w.pNext = i
        L.vkUpdateDescriptorSets(s.d, 1, w, 0, ffi.NULL)
    def set(s, g, **k):
        for a, v in k.items():
            if a not in g.tab: continue
            sl, ty, c = g.tab[a]; v = np.asarray(v, 'i4' if ty[0] == 'i' else 'f4'); U = g.U.view('i4') if ty[0] == 'i' else g.U
            if ty == 'mat3': v = v.reshape(-1, 3, 3); U[sl:sl + 3 * len(v), :3] = v.reshape(-1, 3)
            else: v = v.reshape(max(c, 1), -1); U[sl:sl + len(v), :v.shape[1]] = v
    def run(s, g, x, y=1, rec=None):
        g.ub.np[:g.U.nbytes] = g.U.view('u1').ravel(); s.begin()
        if rec: rec()
        s.go(g, x, y); s.end()
    def go(s, g, x, y=1, j=0, pc=(0, 0, 0, 0), bar=True):
        L.vkCmdBindPipeline(s.cb, 1, g.p); L.vkCmdBindDescriptorSets(s.cb, 1, g.pl, 0, 1, g.dp[j], 0, ffi.NULL); L.vkCmdPushConstants(s.cb, g.pl, 0x20, 0, 16, ffi.new('int32_t[4]', pc)); L.vkCmdDispatch(s.cb, x, y, 1); s.barrier() if bar else None
