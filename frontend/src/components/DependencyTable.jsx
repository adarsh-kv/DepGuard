import { VERSION_MISSING, displayText } from '../utils/format'

const COLUMNS = ['Group ID', 'Artifact ID', 'Version', 'Scope', 'Type', 'Relationship', 'Depth']

export default function DependencyTable({ dependencies }) {
  return (
    <div className="overflow-x-auto rounded-md border border-slate-200 bg-white">
      <table className="w-full min-w-[44rem] text-left text-sm">
        <thead className="border-b border-slate-200 bg-slate-50 text-slate-600">
          <tr>
            {COLUMNS.map((column) => (
              <th key={column} scope="col" className="px-3 py-2 font-medium">
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {dependencies.map((dependency, index) => (
            <tr key={dependency.dependency_id ?? index} className="hover:bg-slate-50">
              <td className="px-3 py-2 font-mono text-xs break-all">{displayText(dependency.group_id)}</td>
              <td className="px-3 py-2 font-mono text-xs break-all">{displayText(dependency.artifact_id)}</td>
              <td className="px-3 py-2">
                {dependency.version ? (
                  <span className="font-mono text-xs">{dependency.version}</span>
                ) : (
                  <span className="text-slate-500 italic">{VERSION_MISSING}</span>
                )}
              </td>
              <td className="px-3 py-2">{displayText(dependency.scope)}</td>
              <td className="px-3 py-2">{displayText(dependency.dependency_type)}</td>
              <td className="px-3 py-2">{dependency.is_direct ? 'Direct' : 'Transitive'}</td>
              <td className="px-3 py-2 tabular-nums">{displayText(dependency.dependency_depth)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
