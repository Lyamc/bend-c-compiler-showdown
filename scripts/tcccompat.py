import re
from harness import ROOT
PROGRAMS=['hello','bitonic','mandelbrot','lexer']

def prepare(name):
 s=(ROOT/(name+'.c')).read_bytes().decode('utf8')
 lines=s.splitlines(keepends=True)
 idx=[i for i,l in enumerate(lines) if l.startswith('#if !_WIN32 && __has_attribute(preserve_none)')]
 assert len(idx)==1
 i=idx[0]
 assert '__OPTIMIZE__' in lines[i+1]
 end='\r\n' if lines[i].endswith('\r\n') else '\n'
 # TCC does not support __has_attribute. This condition is always false on Windows.
 lines[i]='#if 0 /* TCC on Windows: preserve_none/preserve_most are not used */'+end
 lines[i+1]=end
 # TCC treats MSVC #pragma comment(lib, ...) as required .lib files.
 # The equivalent .def libraries are linked explicitly with -l.
 for j,l in enumerate(lines):
  if l.startswith('#pragma comment(lib,'):
   lines[j]=l[len(l.rstrip('\r\n')):]
 text=''.join(lines)
 # This TCC Windows release does not execute GNU constructors.
 ctors=[c for c in re.findall(r'static void __attribute__\(\(constructor\)\) (\w+)\(void\) \{',text) if c!='cuda_load_use']  # cuda_load_use is inside #ifdef BEND_CUDA in current generated C
 text=text.replace('static void __attribute__((constructor)) ','static void ')
 main='int main(int argc, char** argv) {'
 assert text.count(main)==1
 calls=''.join('  '+c+'();\n' for c in ctors)
 text=text.replace(main,main+'\n'+calls,1)
 return text.encode('utf8')

def adapt_tcc(name):
 p=ROOT/(name+'-tcc.c')
 p.write_bytes(prepare(name))
 return p

if __name__=='__main__':
 for n in PROGRAMS:
  adapt_tcc(n)
