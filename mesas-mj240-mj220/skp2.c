#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <math.h>
typedef struct { void *p; } R; typedef struct { double a[3]; } V; typedef struct { double u,v; } UV;
typedef struct { size_t n; UV xy[4]; size_t idx[4]; R material; } Mat; typedef struct { V min,max; } Box; typedef struct { unsigned char r,g,b,a; } RGBA;
extern void SUInitialize(void),SUTerminate(void); extern R SUGroupToDrawingElement(R);
extern int SUModelCreate(R*),SUModelRelease(R*),SUModelGetEntities(R,R*),SUModelSetName(R,const char*),SUModelSetDescription(R,const char*),SUModelSaveToFile(R,const char*),SUModelCreateFromFile(R*,const char*),SUModelGetVersion(R,int*,int*,int*);
extern int SUMaterialCreate(R*),SUMaterialSetName(R,const char*),SUMaterialSetColor(R,const RGBA*),SUMaterialSetTexture(R,R),SUMaterialSetType(R,int),SUTextureCreateFromFile(R*,const char*,double,double),SUTextureSetFileName(R,const char*),SUMaterialGetTexture(R,R*),SUTextureGetImageRep(R,R*);
extern int SUImageRepCreate(R*),SUImageRepRelease(R*),SUImageRepGetPixelDimensions(R,size_t*,size_t*);
extern int SUGeometryInputCreate(R*),SUGeometryInputRelease(R*),SUGeometryInputSetVertices(R,size_t,const V*),SUGeometryInputAddFace(R,R*,size_t*),SUGeometryInputFaceSetFrontMaterial(R,size_t,const Mat*);
extern int SULoopInputCreate(R*),SULoopInputAddVertexIndex(R,size_t),SULoopInputEdgeSetSmooth(R,size_t,bool),SULoopInputEdgeSetSoft(R,size_t,bool);
extern int SUEntitiesFill(R,R,bool),SUEntitiesGetNumFaces(R,size_t*),SUEntitiesGetFaces(R,size_t,R*,size_t*),SUFaceGetFrontMaterial(R,R*),SUDrawingElementGetBoundingBox(R,Box*);
extern int SUEntitiesAddGroup(R,R),SUEntitiesGetGroups(R,size_t,R*,size_t*),SUGroupCreate(R*),SUGroupSetTransform(R,const double*),SUGroupGetEntities(R,R*),SUGroupSetName(R,const char*),SUGroupGetName(R,R*);
extern int SUModelGetCamera(R,R*),SUCameraSetOrientation(R,const V*,const V*,const V*),SUCameraSetPerspective(R,bool),SUCameraSetPerspectiveFrustumFOV(R,double),SUStringCreate(R*),SUStringRelease(R*),SUStringGetUTF8(R,size_t,char*,size_t*);
#define T(x) do{int e=(x);if(e){fprintf(stderr,"linha %d %s -> %d\n",__LINE__,#x,e);exit(2);}}while(0)
static char*lin(FILE*f){static char b[2048];if(!fgets(b,2048,f))exit(3);b[strcspn(b,"\n")]=0;return strdup(b);}
int main(int c,char**a){ SUInitialize(); R mo={0},en={0};
 if(!strcmp(a[1],"build")){ T(SUModelCreate(&mo));T(SUModelGetEntities(mo,&en));FILE*mf=fopen(a[3],"r");T(!mf);T(SUModelSetName(mo,lin(mf)));T(SUModelSetDescription(mo,lin(mf)));int nm_=atoi(lin(mf));
  char*nm[8],*tx[8];RGBA co[8];R m[8]={0};for(int j=0;j<nm_;j++){nm[j]=lin(mf);int r,g,b;T(sscanf(lin(mf),"%d %d %d",&r,&g,&b)!=3);co[j]=(RGBA){r,g,b,255};tx[j]=lin(mf);}
  for(int j=0;j<nm_;j++){T(SUMaterialCreate(&m[j]));T(SUMaterialSetName(m[j],nm[j]));T(SUMaterialSetColor(m[j],&co[j]));if(tx[j][0]!='-'){R t={0};T(SUTextureCreateFromFile(&t,tx[j],1,1));T(SUTextureSetFileName(t,tx[j]));T(SUMaterialSetTexture(m[j],t));T(SUMaterialSetType(m[j],1));}}
  int ng;T(scanf("%d",&ng)!=1);char*gn[16];for(int j=0;j<ng;j++)gn[j]=lin(mf);
  for(int g=0;g<ng;g++){size_t n,f;T(scanf("%zu%zu",&n,&f)!=2);V*v=calloc(n,sizeof(V));for(size_t i=0;i<n;i++)for(int j=0;j<3;j++){T(scanf("%lf",&v[i].a[j])!=1);v[i].a[j]*=100/.0254;}
   R gr={0},in={0},ge={0};T(SUGroupCreate(&gr));T(SUEntitiesAddGroup(en,gr));T(SUGroupSetName(gr,gn[g]));T(SUGroupGetEntities(gr,&in));T(SUGeometryInputCreate(&ge));T(SUGeometryInputSetVertices(ge,n,v));
   for(size_t i=0;i<f;i++){int mi,k;T(scanf("%d%d",&mi,&k)!=2);R lo={0};Mat ma={0};ma.material=m[mi];ma.n=tx[mi][0]!='-'?3:0;T(SULoopInputCreate(&lo));int so[16];for(int j=0;j<k;j++){size_t ix;double u,w;T(scanf("%zu%lf%lf%d",&ix,&u,&w,&so[j])!=4);T(SULoopInputAddVertexIndex(lo,ix));if(j<3){ma.idx[j]=ix;ma.xy[j].u=u;ma.xy[j].v=w;}}
    for(int j=0;j<k;j++)if(so[j]){T(SULoopInputEdgeSetSmooth(lo,j,true));T(SULoopInputEdgeSetSoft(lo,j,true));}size_t fi;T(SUGeometryInputAddFace(ge,&lo,&fi));T(SUGeometryInputFaceSetFrontMaterial(ge,fi,&ma));}
   T(SUEntitiesFill(in,ge,true));T(SUGeometryInputRelease(&ge));double M[16]={.01,0,0,0,0,.01,0,0,0,0,.01,0,0,0,0,1};T(SUGroupSetTransform(gr,M));free(v);}
  R cam={0};T(SUModelGetCamera(mo,&cam));V eye={{-125,-125,70}},ta={{0,0,14}},up={{0,0,1}};T(SUCameraSetPerspective(cam,true));T(SUCameraSetPerspectiveFrustumFOV(cam,30));T(SUCameraSetOrientation(cam,&eye,&ta,&up));T(SUModelSaveToFile(mo,a[2]));
 }else{T(SUModelCreateFromFile(&mo,a[2]));T(SUModelGetEntities(mo,&en));R gr[16];size_t gc;T(SUEntitiesGetGroups(en,16,gr,&gc));double lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9};
  for(size_t g=0;g<gc;g++){R in={0},st={0};char nm[128];size_t l,n,nt=0,w=0,h=0;T(SUStringCreate(&st));T(SUGroupGetName(gr[g],&st));T(SUStringGetUTF8(st,128,nm,&l));T(SUGroupGetEntities(gr[g],&in));Box b;T(SUDrawingElementGetBoundingBox(SUGroupToDrawingElement(gr[g]),&b));T(SUEntitiesGetNumFaces(in,&n));R*fa=calloc(n,sizeof(R));T(SUEntitiesGetFaces(in,n,fa,&n));
   for(size_t i=0;i<n;i++){R ma={0},t={0};if(!SUFaceGetFrontMaterial(fa[i],&ma)&&!SUMaterialGetTexture(ma,&t)&&t.p){if(!nt){R im={0};T(SUImageRepCreate(&im));T(SUTextureGetImageRep(t,&im));T(SUImageRepGetPixelDimensions(im,&w,&h));}nt++;}}
   for(int j=0;j<3;j++){lo[j]=fmin(lo[j],b.min.a[j]*25.4);hi[j]=fmax(hi[j],b.max.a[j]*25.4);}printf("grupo '%s': %zu faces, %zu com textura %zux%zu\n",nm,n,nt,w,h);}
  int x,y,z;T(SUModelGetVersion(mo,&x,&y,&z));printf("versao %d.%d.%d | caixa mm %.1f x %.1f x %.1f | piso %.3f | centro %.2f %.2f\n",x,y,z,hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2],lo[2],(hi[0]+lo[0])/2,(hi[1]+lo[1])/2);}
 T(SUModelRelease(&mo));SUTerminate();return 0;}
