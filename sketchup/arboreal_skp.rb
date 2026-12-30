# encoding: UTF-8
# A execução deste arquivo só define o conversor. Use os métodos descritos no README.
require 'json'
require 'digest/sha2'
require 'zlib'
require 'stringio'
require 'tmpdir'

module ArboREAL
  module ConversorSKP
    extend self
    BASE = File.expand_path(__dir__)
    DICT = 'ArboREAL'
    MM = 25.4
    TOL = 0.01
    # A geometria é criada ampliada para as arestas curtas e o grupo recebe a
    # transformação inversa. Medidas e testes são sempre da peça em escala real.
    FACTOR = 100.0
    RIGHTS_SHA = 'a255485885cb39af2e0a136ff2639efc517cefe9ecce8133af655d7ff30ad6fe'

    def check(test, message)
      raise ArgumentError, message unless test
    end

    def catalog
      check(Digest::SHA256.file(File.join(BASE, 'RIGHTS.md')).hexdigest == RIGHTS_SHA, 'Termos divergentes')
      data = JSON.parse(File.binread(File.join(BASE, 'modelos.json')))
      ids = data.map { |r| r.fetch('id') }
      check(ids.length == 39 && ids.uniq == ids, 'Lote diferente da edição prevista')
      data.each do |r|
        key = r.fetch('id')
        check(key.match?(/\A[a-z]+-[0-9]+\z/) && r.fetch('arquivo') == "malhas/#{key}.json.gz", 'Código inválido')
        check(r.fetch('url') == "https://www.arboreal.com.br/modelos/#{key}/", 'URL de origem divergente')
        check(r.fetch('medidas_mm').length == 3 && r['medidas_mm'].all? { |v| v > 0 }, 'Dimensões inválidas')
      end
      data
    end

    def read_parts(row)
      raw = File.binread(File.join(BASE, row.fetch('arquivo')))
      check(Digest::SHA256.hexdigest(raw) == row.fetch('sha256'), "Arquivo divergente em #{row['id']}")
      parts = Zlib::GzipReader.wrap(StringIO.new(raw)) { |gz| JSON.parse(gz.read) }
      check(parts.size == row['partes'], 'Contagem de partes')
      check(parts.sum { |p| p['poligonos'].size } == row['faces'], 'Contagem de triângulos')
      check(parts.sum { |p| p['omitidos'] } == row['omitidos'], 'Contagem de faces sem área')
      parts
    end

    def verify_extents(row, lo, hi)
      size = (0..2).map { |i| hi[i] - lo[i] }
      diff = size.zip(row['medidas_mm']).map { |a,b| (a-b).abs }.max
      check(diff <= TOL && lo[2].abs <= TOL, "Dimensões ou piso divergentes em #{row['id']}")
      { 'medidas_mm' => size.map { |v| v.round(6) }, 'erro_max_mm' => diff.round(6), 'piso_mm' => lo[2].round(6) }
    end

    def geometry_check(row, parts)
      lo = [Float::INFINITY] * 3
      hi = [-Float::INFINITY] * 3
      min_edge = Float::INFINITY
      parts.each do |part|
        coords = part.fetch('pontos_mm')
        coords.each do |p|
          check(p.size == 3 && p.all?(&:finite?), 'Coordenada inválida')
          # Exercita a ida para polegadas e a volta à escala final.
          p.each_with_index do |v,i|
            final = (v * FACTOR / MM) / FACTOR * MM
            check((v-final).abs < 1e-7, 'Conversão de unidades')
            lo[i] = final if final < lo[i]
            hi[i] = final if final > hi[i]
          end
        end
        directed = {}
        total = 0.0
        part.fetch('poligonos').each do |tri|
          check(tri.size == 3 && tri.all? { |v| v.is_a?(Integer) && v.abs.between?(1,coords.size) }, 'Índices inválidos')
          ids = tri.map { |v| v.abs-1 }
          check(ids.uniq.size == 3, 'Face degenerada')
          a,b,c = ids.map { |id| coords[id] }
          total += a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0])
          ids.each_with_index do |i,n|
            j = ids[(n+1)%3]
            check(!directed.key?([i,j]),'Aresta repetida')
            directed[[i,j]] = tri[n] < 0
            p,q = coords[i],coords[j]
            length = Math.sqrt((p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2)
            min_edge = length if length < min_edge
          end
        end
        check(total > 0, 'Orientação invertida')
        check(directed.all? { |(i,j),soft| directed[[j,i]] == soft }, 'Componente aberto ou suavização inconsistente')
      end
      check(min_edge * FACTOR / MM > 0.001, 'Aresta abaixo da tolerância de construção')
      verify_extents(row,lo,hi).merge('id'=>row['id'], 'partes'=>parts.size, 'faces'=>row['faces'],
        'vertices'=>parts.sum { |p| p['pontos_mm'].size }, 'omitidos'=>row['omitidos'],
        'menor_aresta_mm'=>min_edge.round(9))
    end

    def conferir_fontes
      catalog.map { |row| geometry_check(row, read_parts(row)) }
    end

    def make_materials(model, row)
      wood = row['madeira'].include?('sem brancal') ? [137,84,47] : [166,115,72]
      colors = { 'Pequia'=>[row['madeira'],wood], 'Grafite'=>['Grafite',[54,55,56]] }
      colors.transform_values do |name, rgb|
        mat = model.materials.add("ArboREAL | #{name}")
        mat.color = Sketchup::Color.new(*rgb)
        mat
      end
    end

    def set_info(entity, row)
      %w[id nome url madeira credito licenca glb_sha256 medidas_mm].each do |k|
        entity.set_attribute(DICT,k,row.fetch(k))
      end
      entity.set_attribute(DICT,'marca','ArboREAL')
      entity.set_attribute(DICT,'uso','Referência de interiores com crédito. Sem redistribuição do ativo ou fabricação por terceiros.')
    end

    def create_part(definition, part, i, mats, row)
      group = definition.entities.add_group
      group.name = format('%02d %s',i+1,part.fetch('nome'))
      set_info(group,row)
      group.set_attribute(DICT,'parte',i)
      points,faces = part.fetch('pontos_mm'),part.fetch('poligonos')
      mesh = Geom::PolygonMesh.new(points.size,faces.size)
      points.each_with_index do |point,idx|
        location = Geom::Point3d.new(*point.map { |v| v * FACTOR / MM })
        check(mesh.add_point(location) == idx+1, 'O leitor uniu vértices diferentes')
      end
      faces.each { |tri| check(mesh.add_polygon(*tri) > 0, 'Falha ao adicionar triângulo') }
      flags = Geom::PolygonMesh::SOFTEN_BASED_ON_INDEX | Geom::PolygonMesh::SMOOTH_SOFT_EDGES
      mat = mats.fetch(part.fetch('material'))
      check(group.entities.fill_from_mesh(mesh,true,flags,mat,mat), 'Falha na criação de faces')
      factor = 1.0 / FACTOR
      group.transformation = Geom::Transformation.scaling(factor,factor,factor)
    end

    # Confere todas as posições após aplicar as transformações de cada grupo.
    def verify_points(expected, actual)
      check(expected.size == actual.size, 'Contagem de vértices divergente')
      keyed = {}
      expected.each do |p|
        k = p.map { |x| (x * 10_000).round }
        check(!keyed.key?(k), 'Vértices de referência coincidentes')
        keyed[k] = p
      end
      actual.each do |p|
        k = p.map { |x| (x * 10_000).round }
        source = keyed.delete(k)
        if source.nil?
          # Ponto sobre a fronteira de arredondamento.
          alt = keyed.find { |_,v| (0..2).all? { |axis| (p[axis]-v[axis]).abs < 1e-5 } }
          source = keyed.delete(alt[0]) if alt
        end
        check(source && (0..2).all? { |axis| (p[axis]-source[axis]).abs < 1e-5 }, 'Posição ou eixo divergente')
      end
      check(keyed.empty?, 'Faltam vértices')
    end

    def verify_definition(definition, row, parts)
      check(definition && definition.valid?, 'Definição inválida')
      definition.invalidate_bounds
      box = definition.bounds
      lo,hi = [box.min,box.max].map { |p| p.to_a.map { |v| v.to_f * MM } }
      result = verify_extents(row,lo,hi)
      groups = definition.entities.grep(Sketchup::Group)
      check(groups.size == parts.size && definition.entities.length == groups.size, 'Partes divergentes')
      groups.sort_by { |g| g.get_attribute(DICT,'parte',-1) }.each_with_index do |group,i|
        check(group.get_attribute(DICT,'parte') == i, 'Índice da parte')
        %w[id credito licenca glb_sha256].each do |k|
          check(group.get_attribute(DICT,k) == row[k], 'Crédito ou origem divergente')
        end
        check(group.entities.grep(Sketchup::Face).size == parts[i]['poligonos'].size, 'Contagem de faces divergente')
        edges = group.entities.grep(Sketchup::Edge)
        check(edges.all? { |edge| edge.faces.size == 2 }, 'Malha aberta no SketchUp')
        vertices = edges.flat_map(&:vertices).uniq
        transform = group.transformation
        actual = vertices.map { |v| v.position.transform(transform).to_a.map { |x| x.to_f * MM } }
        verify_points(parts[i]['pontos_mm'],actual)
      end
      result.merge('partes'=>groups.size,'faces'=>row['faces'])
    end

    def temporary(model, name)
      check(model.start_operation(name,true), 'Não foi possível iniciar operação temporária')
      begin
        yield
      ensure
        check(model.abort_operation, 'A operação temporária não foi desfeita')
      end
    end

    def convert_one(model, row, folder)
      parts = read_parts(row)
      geometry_check(row,parts)
      stage = File.join(folder,'pendente-'+row['id']+'.skp')
      final = File.join(folder,row['id']+'.skp')
      check(!File.exist?(stage) && !File.exist?(final), 'O arquivo já existe')
      temporary(model,'ArboREAL | Criar referência') do
        definition = model.definitions.add("ArboREAL #{row['id']} | #{row['nome']}")
        definition.description = row['credito']
        set_info(definition,row)
        mats = make_materials(model,row)
        parts.each_with_index { |p,i| create_part(definition,p,i,mats,row) }
        verify_definition(definition,row,parts)
        check(definition.save_as(stage) && File.size?(stage), 'Falha de gravação')
      end
      # Nenhuma definição do arquivo recém-gravado pode permanecer no modelo.
      check(model.definitions.none? { |d| d.path == stage }, 'A definição permaneceu carregada')
      result = temporary(model,'ArboREAL | Conferir arquivo salvo') do
        loaded = model.definitions.load(stage)
        verify_definition(loaded,row,parts)
      end
      File.rename(stage,final)
      result.merge('id'=>row['id'],'arquivo'=>File.basename(final),'sha256'=>Digest::SHA256.file(final).hexdigest,
                   'bytes'=>File.size(final),'credito'=>row['credito'],'url'=>row['url'],'licenca'=>row['licenca'])
    end

    def exportar(id = nil)
      check(defined?(Sketchup) && Sketchup.respond_to?(:active_model), 'Use o Console Ruby do SketchUp Desktop')
      check(Sketchup.version.to_i >= 21,'Use o SketchUp 2021 ou posterior')
      model = Sketchup.active_model
      check(model && model.path.to_s.empty? && !model.modified? && !model.active_path,
            'Use um modelo novo, sem alterações, fora da edição de grupos ou componentes.')
      rows = catalog.select { |row| id.nil? || row['id'] == id }
      check(!rows.empty?, 'Código ausente do catálogo')
      folder = Dir.mktmpdir('arboreal-skp-',BASE)
      puts "Saída em #{folder}"
      info = { 'sketchup'=>Sketchup.version, 'validacao'=>'parcial', 'unidade'=>'mm',
               'eixos'=>['comprimento','largura','altura'],'vertical'=>'Z','modelos'=>[] }
      File.binwrite(File.join(folder,'RIGHTS.md'), File.binread(File.join(BASE,'RIGHTS.md')))
      rows.each_with_index do |row,index|
        puts "ArboREAL #{index+1}/#{rows.size}  #{row['id']}"
        info['modelos'] << convert_one(model,row,folder)
        info['validacao'] = 'reaberto_e_conferido' if info['modelos'].size == rows.size
        File.binwrite(File.join(folder,'resultado.json'),JSON.pretty_generate(info)+"\n")
      end
      puts "Conferidos #{rows.size} arquivos em #{folder}"
      folder
    end
  end
end
