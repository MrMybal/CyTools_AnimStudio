"""Run with a test interpreter containing the official MCP client (not a runtime dependency)."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'app'))
from animstudio.platforms import interpreter

async def main():
    args=StdioServerParameters(command=str(interpreter()),
        args=[str(ROOT/'app/tool.py'),'--data-dir',str(ROOT/'data/tests/mcp-verified'),'mcp'])
    async with stdio_client(args) as (read,write):
        async with ClientSession(read,write) as session:
            init=await session.initialize()
            async def call(name,arguments):
                reply=await session.call_tool('cy_tools_call',{'name':name,'arguments':arguments})
                assert not reply.isError,str(reply)
                return reply.structuredContent['result']
            checked=[]
            neural='--kimodo' in sys.argv
            cases=[('text_to_animation',{'prompt':'A person waves with their right hand.','engine':'kimodo',
                     'duration_seconds':3,'device':'cuda','text_encoder_device':'cpu' if '--encoder-cpu' in sys.argv else 'auto','steps':50})] if neural else [
                     ('text_to_animation',{'prompt':'wave','duration_seconds':.4}),
                     ('video_to_animation',{'video_file':str(ROOT/'data/tests/fixtures/pose-motion.avi')})]
            for operation,params in cases:
                job=await call('operations.'+operation,{'parameters':params})
                for _ in range(2400 if neural else 500):
                    result=await call('jobs.get_job',{'jobId':job['jobId']})
                    if result['state'] in ('Completed','Failed','Cancelled'):break
                    await asyncio.sleep(.1 if neural else .03)
                assert result['state']=='Completed',result.get('error')
                export=await call('artifacts.export_job',{'jobId':job['jobId'],'destination':str(ROOT/'data/reports/mcp-exports')})
                assert Path(export['outputs']['motion_file']).is_file()
                await call('tasks.finish_task',{'sessionId':job['sessionId']})
                assert not Path(result['outputs']['motion_file']).exists()
                assert Path(export['outputs']['motion_file']).is_file()
                checked.append({'operation':operation,'frames':result['outputs']['frames'],'state':'Completed','exported':True,'temporary_removed':True,
                                'parameters':params,'outputs':export['outputs']})
            report={'server':init.serverInfo.name,'native_gateway':True,'checks':checked}
            (ROOT/('data/reports/kimodo-mcp-validation.json' if neural else 'data/reports/mcp-validation.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))

if __name__=='__main__':asyncio.run(main())
