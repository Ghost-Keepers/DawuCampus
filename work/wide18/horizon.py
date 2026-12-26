def landscape(s):
 s=s.replace('const shared={planMode','const shared={viewPos:{value:cam.position},planMode').replace('uniform float planMode;', 'uniform vec3 viewPos;uniform float planMode;')
 j=s.index('vec3 bg=mix(atmosphere(ray)')
 k=s.index('if(planMode>',j)
 return s[:j]+"""
   vec3 bg=atmosphere(ray);
   if(ray.y<-.0001){
     float meters=(viewPos.y+.46)/max(-ray.y,.0001);
     vec2 xz=viewPos.xz+ray.xz*meters;
     float n=weather(xz*.00145)+.27*weather(xz*.008)+.18*weather(xz*.032);
     vec3 land=mix(vec3(.057,.112,.057),vec3(.237,.313,.146),smoothstep(.37,1.03,n));
     land*=.90+.19*weather(xz*.21);
     float bank=dot(xz,vec2(.86,.51))+137.+6.*sin(xz.y*.034);
     vec3 water=mix(vec3(.101,.211,.235),vec3(.206,.32,.34),weather(xz*vec2(.021,.11)));
     land=mix(land,water,(1.-smoothstep(8.,11.,abs(bank)))*smoothstep(100.,157.,-xz.x));
     bg=mix(bg,land,exp(-meters*.0027)*smoothstep(.0,.071,-ray.y));
   }
   """+s[k:]

