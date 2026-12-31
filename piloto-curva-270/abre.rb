# encoding: UTF-8
require 'json'
D=ENV['PILOTO']+'/skpt/'
def olha
  m=Sketchup.active_model; r={'versao'=>Sketchup.version,'titulo'=>m.title,'grupos'=>[]}
  m.entities.grep(Sketchup::Group).each{|g| b=g.bounds; f=g.entities.grep(Sketchup::Face); e=g.entities.grep(Sketchup::Edge)
    r['grupos']<<{'nome'=>g.name,'faces'=>f.size,'com_textura'=>f.count{|x|x.material&&x.material.texture},'avesso'=>f.count{|x|x.back_material}, 'arestas'=>e.size,'suaves'=>e.count{|x|x.soft?},'abertas'=>e.count{|x|x.faces.size!=2},'solido'=>g.manifold?,'volume_m3'=>(g.volume*0.0254**3).round(4),'cm'=>[b.width,b.height,b.depth].map{|x|(x.to_f*2.54).round(1)},'piso_mm'=>(b.min.z.to_f*25.4).round(3)}}
  v=m.active_view
  [['f',[-125,-120,68],[-3,2,14]],['t',[125,-110,62],[4,2,14]]].each{|n,a,c| v.camera=Sketchup::Camera.new(a,c,[0,0,1],true,32); v.invalidate; v.refresh; v.write_image(filename: D+"su-#{n}.png",width:1500,height:950,antialias:true)}
  File.write(D+'su.json',JSON.pretty_generate(r))
rescue => e
  File.write(D+'su-erro.txt',e.full_message)
ensure
  UI.start_timer(1.0){Sketchup.quit}
end
$t=0; $id=UI.start_timer(2.0,true){ $t+=1; m=Sketchup.active_model; if m && m.entities.length>=2 then UI.stop_timer($id); UI.start_timer(2.0){olha} elsif $t==6 then Sketchup.open_file(D+"copia.skp") elsif $t>30 then UI.stop_timer($id); File.write(D+"su-erro.txt","sem modelo") end }
