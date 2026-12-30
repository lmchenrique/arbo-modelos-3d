# encoding: UTF-8
# Executar no Ruby comum, fora do SketchUp. Não grava arquivos SKP.
require_relative 'arboreal_skp'

module ConferenciaArboREAL
  extend self
  C = ArboREAL::ConversorSKP

  def rejects(name)
    yield
    raise "O teste deveria ter recusado #{name}"
  rescue ArgumentError
    name
  end

  def run
    rows = C.catalog
    checks = rows.map do |row|
      parts = C.read_parts(row)
      metrics = C.geometry_check(row,parts)
      parts.each do |part|
        pts = part['pontos_mm']
        simulated = pts.reverse.map do |p|
          p.map { |v| (v*C::FACTOR/C::MM) * (1.0/C::FACTOR) * C::MM }
        end
        C.verify_points(pts,simulated)
      end
      metrics
    end
    first = rows.first
    raw = C.read_parts(first)
    negative = []
    negative << rejects('Escala incorreta') { C.verify_extents(first,[0,0,0],[24,10,7.6]) }
    negative << rejects('Piso deslocado') { C.verify_extents(first,[0,0,1],[2400,1000,761]) }
    negative << rejects('Eixos trocados') { C.verify_extents(first,[0,0,0],[2400,760,1000]) }
    negative << rejects('Arquivo divergente') { C.read_parts(first.merge('sha256'=>'0'*64)) }
    pts = raw.first['pontos_mm']
    negative << rejects('Espelhamento') { C.verify_points(pts,pts.map { |x,y,z| [-x,y,z] }) }
    negative << rejects('Ponto removido') { C.verify_points(pts,pts[0...-1]) }
    raw.first['poligonos'].pop
    negative << rejects('Componente aberto') { C.geometry_check(first,raw) }
    unless defined?(Sketchup)
      negative << rejects('Exportação externa ao SketchUp') { C.exportar('mj-240') }
    end
    totals = %w[partes faces vertices omitidos].to_h { |k| [k,checks.sum { |m| m[k] }] }
    raise 'Contagem de origem' unless totals.values == [286,178468,89792,32]
    puts JSON.pretty_generate({
      'etapa'=>'Verificação das fontes sem SketchUp', 'ruby'=>RUBY_VERSION,
      'skp_gravado'=>false, 'skp_reaberto'=>false, 'total'=>checks.size, 'totais'=>totals,
      'erro_maximo_mm'=>checks.map { |r| r['erro_max_mm'] }.max,
      'maior_desvio_piso_mm'=>checks.map { |r| r['piso_mm'].abs }.max,
      'casos_recusados'=>negative, 'modelos'=>checks
    })
  end
end

ConferenciaArboREAL.run if __FILE__ == $PROGRAM_NAME
